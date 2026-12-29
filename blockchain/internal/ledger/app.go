package ledger

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"sync"

	db "github.com/cometbft/cometbft-db"
	abci "github.com/cometbft/cometbft/abci/types"
)

type App struct {
	abci.BaseApplication
	mu      sync.Mutex
	store   db.DB
	current State
	pending *State
}

var _ abci.Application = (*App)(nil)
var stateKey = []byte("committed-v1")

// One synchronous LevelDB value couples the replay cursor to the state digest.
func snapshot(s State) []byte {
	data := Object{"height": s.Height, "hash": Hash(Domain("CLP/STATE/1", s.Document())), "state": s.Document()}
	b := Encode(data)
	return append([]byte(Hash(b)), b...)
}
func Open(store db.DB, key string, create bool) (*App, error) {
	return OpenNetwork(store, key, Chain, create)
}

// Bind replay, application hashes and validation to the deployment's pinned chain.
func OpenNetwork(store db.DB, key, network string, create bool) (*App, error) {
	if rawKey(key, 32) == nil || network == "" {
		return nil, bad
	}
	a := &App{store: store, current: State{network: network, Key: key, Events: []Object{}}}
	raw, err := store.Get(stateKey)
	if err != nil {
		return nil, err
	}
	if create {
		if raw != nil {
			return nil, errors.New("existing chain")
		}
		return a, store.SetSync(stateKey, snapshot(a.current))
	}
	if len(raw) < 65 || Hash(raw[64:]) != string(raw[:64]) {
		return nil, errors.New("missing or damaged application state")
	}
	var disk struct {
		Height int64
		State  struct {
			Events []struct {
				Height int64
				Tx     json.RawMessage
			}
		}
	}
	if json.Unmarshal(raw[64:], &disk) != nil || disk.Height < 0 {
		return nil, bad
	}
	last := int64(0)
	for _, e := range disk.State.Events {
		if e.Height < 1 || e.Height < last || e.Height > disk.Height {
			return nil, bad
		}
		next, reason := a.current.Apply(e.Tx, e.Height)
		if reason != "" {
			return nil, bad
		}
		last = e.Height
		a.current = next
	}
	a.current.Height = disk.Height
	if !bytes.Equal(raw, snapshot(a.current)) {
		return nil, errors.New("state/genesis mismatch")
	}
	return a, nil
}
func (a *App) read() State { a.mu.Lock(); defer a.mu.Unlock(); return a.current }

func (a *App) Info(context.Context, *abci.RequestInfo) (*abci.ResponseInfo, error) {
	s := a.read()
	return &abci.ResponseInfo{Data: s.chainID(), Version: "1", AppVersion: 1, LastBlockHeight: s.Height, LastBlockAppHash: s.AppHash()}, nil
}
func (a *App) InitChain(_ context.Context, r *abci.RequestInitChain) (*abci.ResponseInitChain, error) {
	s := a.read()
	var g Object
	if s.Height != 0 || r.ChainId != s.chainID() || json.Unmarshal(r.AppStateBytes, &g) != nil || !fields(g, "public_key signer_id") || str(g, "public_key") != s.Key || str(g, "signer_id") != Signer {
		return nil, bad
	}
	return &abci.ResponseInitChain{AppHash: s.AppHash()}, nil
}
func (a *App) Query(_ context.Context, r *abci.RequestQuery) (*abci.ResponseQuery, error) {
	s := a.read()
	if r.Path != "/state" || r.Prove || len(r.Data) > 0 || (r.Height != 0 && r.Height != s.Height) {
		return &abci.ResponseQuery{Code: 1, Log: "current /state only"}, nil
	}
	return &abci.ResponseQuery{Height: s.Height, Value: Encode(s.Document())}, nil
}
func code(reason string) uint32 {
	if reason != "" {
		return 1
	}
	return 0
}
func (a *App) CheckTx(_ context.Context, r *abci.RequestCheckTx) (*abci.ResponseCheckTx, error) {
	s := a.read()
	_, why := s.Apply(r.Tx, s.Height+1)
	return &abci.ResponseCheckTx{Code: code(why), Log: why}, nil
}
func (a *App) PrepareProposal(_ context.Context, r *abci.RequestPrepareProposal) (*abci.ResponsePrepareProposal, error) {
	s := a.read()
	out := &abci.ResponsePrepareProposal{}
	left := r.MaxTxBytes
	for _, raw := range r.Txs {
		if int64(len(raw)) > left {
			continue
		}
		if next, why := s.Apply(raw, r.Height); why == "" {
			s = next
			left -= int64(len(raw))
			out.Txs = append(out.Txs, raw)
		}
	}
	return out, nil
}
func (a *App) ProcessProposal(_ context.Context, r *abci.RequestProcessProposal) (*abci.ResponseProcessProposal, error) {
	s := a.read()
	for _, raw := range r.Txs {
		next, why := s.Apply(raw, r.Height)
		if why != "" {
			return &abci.ResponseProcessProposal{Status: abci.ResponseProcessProposal_REJECT}, nil
		}
		s = next
	}
	return &abci.ResponseProcessProposal{Status: abci.ResponseProcessProposal_ACCEPT}, nil
}
func (a *App) FinalizeBlock(_ context.Context, r *abci.RequestFinalizeBlock) (*abci.ResponseFinalizeBlock, error) {
	a.mu.Lock()
	defer a.mu.Unlock()
	s := a.current
	if r.Height != s.Height+1 || a.pending != nil {
		return nil, errors.New("unexpected finalize height or pending block")
	}
	out := &abci.ResponseFinalizeBlock{}
	for _, raw := range r.Txs {
		next, why := s.Apply(raw, r.Height)
		s = next
		out.TxResults = append(out.TxResults, &abci.ExecTxResult{Code: code(why), Log: why})
	}
	s.Height = r.Height
	a.pending = &s
	out.AppHash = s.AppHash()
	return out, nil
}
func (a *App) Commit(context.Context, *abci.RequestCommit) (*abci.ResponseCommit, error) {
	a.mu.Lock()
	defer a.mu.Unlock()
	if a.pending == nil {
		return nil, errors.New("no finalized block")
	}
	if err := a.store.SetSync(stateKey, snapshot(*a.pending)); err != nil {
		return nil, err
	}
	a.current = *a.pending
	a.pending = nil
	return &abci.ResponseCommit{}, nil
}
