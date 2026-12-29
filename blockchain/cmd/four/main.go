// Four local validators. Run from blockchain/ under the bounded Python parent.
package main

import (
	"bufio"
	"context"
	"encoding/base64"
	"encoding/json"
	"errors"
	"fmt"
	"net"
	"os"
	"os/signal"
	"path/filepath"
	"regexp"
	"strconv"
	"strings"
	"time"

	"careledger.local/feasibility/internal/ledger"
	db "github.com/cometbft/cometbft-db"
	abci "github.com/cometbft/cometbft/abci/types"
	cfg "github.com/cometbft/cometbft/config"
	"github.com/cometbft/cometbft/crypto/ed25519"
	"github.com/cometbft/cometbft/libs/log"
	"github.com/cometbft/cometbft/node"
	"github.com/cometbft/cometbft/p2p"
	"github.com/cometbft/cometbft/privval"
	"github.com/cometbft/cometbft/proxy"
	"github.com/cometbft/cometbft/types"
)

const count = 4

var networkID = regexp.MustCompile("^clp-b-[0-9a-f]{16}$")
var peerID = regexp.MustCompile("^[0-9a-f]{40}$")
var invalid = errors.New("invalid four-validator configuration")

type topology struct {
	Chain   string
	Genesis string
	IDs     [count]string
	Ports   [2 * count]int // RPC, P2P pairs
}

func home(root string, i int) string {
	return filepath.Join(root, fmt.Sprintf("v%d", i+1))
}

func (t topology) config(root string, i int) (*cfg.Config, error) {
	if i < 0 || i >= count || !networkID.MatchString(t.Chain) {
		return nil, invalid
	}
	seen := map[int]bool{}
	for _, p := range t.Ports {
		if p < 1024 || p > 65535 || seen[p] {
			return nil, invalid
		}
		seen[p] = true
	}
	c := cfg.DefaultConfig().SetRoot(home(root, i))
	var peers []string
	ids := map[string]bool{}
	for j, id := range t.IDs {
		if !peerID.MatchString(id) || ids[id] {
			return nil, invalid
		}
		ids[id] = true
		if i != j {
			peers = append(peers, fmt.Sprintf("%s@127.0.0.1:%d", id, t.Ports[2*j+1]))
		}
	}
	c.Moniker = fmt.Sprintf("four-%d", i+1)
	c.RPC.ListenAddress = fmt.Sprintf("tcp://127.0.0.1:%d", t.Ports[2*i])
	c.P2P.ListenAddress = fmt.Sprintf("tcp://127.0.0.1:%d", t.Ports[2*i+1])
	c.P2P.ExternalAddress = strings.TrimPrefix(c.P2P.ListenAddress, "tcp://")
	c.P2P.PersistentPeers = strings.Join(peers, ",")
	c.P2P.Seeds = ""
	c.P2P.PexReactor = false
	c.P2P.AddrBookStrict = false
	c.P2P.AllowDuplicateIP = true
	c.P2P.MaxNumInboundPeers = 3
	c.P2P.MaxNumOutboundPeers = 3
	c.FilterPeers = true
	c.RPC.Unsafe = false
	c.RPC.PprofListenAddress = ""
	c.RPC.GRPCListenAddress = ""
	c.Instrumentation.Prometheus = false
	c.Consensus.CreateEmptyBlocks = true
	c.Consensus.CreateEmptyBlocksInterval = 3 * time.Second
	c.Consensus.TimeoutCommit = 600 * time.Millisecond
	c.Mempool.MaxTxBytes = 4096
	c.Mempool.Size = 64
	c.Mempool.MaxTxsBytes = 262144
	return c, c.ValidateBasic()
}

// Membership filters are local transport checks. They never enter Apply or AppHash.
type localApp struct {
	*ledger.App
	allowed map[string]bool
}

func (a localApp) Query(ctx context.Context, r *abci.RequestQuery) (*abci.ResponseQuery, error) {
	ok := false
	switch {
	case strings.HasPrefix(r.Path, "/p2p/filter/addr/"):
		ip, _, err := net.SplitHostPort(strings.TrimPrefix(r.Path, "/p2p/filter/addr/"))
		ok = err == nil && ip == "127.0.0.1"
	case strings.HasPrefix(r.Path, "/p2p/filter/id/"):
		ok = a.allowed[strings.TrimPrefix(r.Path, "/p2p/filter/id/")]
	default:
		return a.App.Query(ctx, r)
	}
	if ok {
		return &abci.ResponseQuery{}, nil
	}
	return &abci.ResponseQuery{Code: 1}, nil
}

func initialize(root string, t topology, signer string) error {
	if !networkID.MatchString(t.Chain) {
		return invalid
	}
	raw, err := base64.RawURLEncoding.Strict().DecodeString(signer)
	if err != nil || len(raw) != 32 {
		return invalid
	}
	used := map[string]bool{string(ed25519.PubKey(raw).Address()): true}
	g := types.GenesisDoc{ChainID: t.Chain, GenesisTime: time.Now().UTC(), InitialHeight: 1,
		ConsensusParams: types.DefaultConsensusParams(),
		AppState:        ledger.Encode(ledger.Object{"signer_id": ledger.Signer, "public_key": signer})}
	g.ConsensusParams.Version.App = 1
	for i := 0; i < count; i++ {
		h := home(root, i)
		if err := os.Mkdir(h, 0700); err != nil {
			return err
		}
		for _, dir := range []string{"config", "data", "application"} {
			if err := os.Mkdir(filepath.Join(h, dir), 0700); err != nil {
				return err
			}
		}
		c := cfg.DefaultConfig().SetRoot(h)
		pv := privval.GenFilePV(c.PrivValidatorKeyFile(), c.PrivValidatorStateFile())
		pv.Save()
		pub, err := pv.GetPubKey()
		if err != nil {
			return err
		}
		nk, err := p2p.LoadOrGenNodeKey(c.NodeKeyFile())
		if err != nil {
			return err
		}
		for _, addr := range []string{string(pub.Address()), string(nk.PubKey().Address())} {
			if used[addr] {
				return invalid
			}
			used[addr] = true
		}
		t.IDs[i] = string(nk.ID())
		g.Validators = append(g.Validators, types.GenesisValidator{PubKey: pub, Power: 1, Name: filepath.Base(h)})
	}
	if err := g.ValidateAndComplete(); err != nil {
		return err
	}
	for i := 0; i < count; i++ {
		c, err := t.config(root, i)
		if err != nil {
			return err
		}
		if err = g.SaveAs(c.GenesisFile()); err != nil {
			return err
		}
		data, err := os.ReadFile(c.GenesisFile())
		if err != nil {
			return err
		}
		if i > 0 && ledger.Hash(data) != t.Genesis {
			return invalid
		}
		t.Genesis = ledger.Hash(data)
		store, err := db.NewGoLevelDB("ledger", filepath.Join(c.RootDir, "application"))
		if err != nil {
			return err
		}
		_, err = ledger.OpenNetwork(store, signer, t.Chain, true)
		if err = errors.Join(err, store.Close()); err != nil {
			return err
		}
	}
	data, err := json.Marshal(t)
	if err != nil {
		return err
	}
	return os.WriteFile(filepath.Join(root, "topology.json"), data, 0600)
}

func genesis(c *cfg.Config, t topology) (*types.GenesisDoc, string, error) {
	data, err := os.ReadFile(c.GenesisFile())
	if err != nil || ledger.Hash(data) != t.Genesis {
		return nil, "", invalid
	}
	g, err := types.GenesisDocFromJSON(data)
	if err != nil || g.ChainID != t.Chain || len(g.Validators) != count || g.InitialHeight != 1 || g.ConsensusParams.Version.App != 1 {
		return nil, "", invalid
	}
	var a map[string]string
	if json.Unmarshal(g.AppState, &a) != nil || len(a) != 2 || a["signer_id"] != ledger.Signer {
		return nil, "", invalid
	}
	seen := map[string]bool{}
	for _, v := range g.Validators {
		addr := string(v.Address)
		if v.Power != 1 || seen[addr] {
			return nil, "", invalid
		}
		seen[addr] = true
	}
	return g, a["public_key"], nil
}

func serve(root string, t topology, i int) (err error) {
	c, err := t.config(root, i)
	if err != nil {
		return err
	}
	g, signer, err := genesis(c, t)
	if err != nil {
		return err
	}
	for _, dir := range []string{c.RootDir, c.DBDir(), filepath.Join(c.RootDir, "application"), filepath.Join(c.RootDir, "config")} {
		resolved, e := filepath.EvalSymlinks(dir)
		if e != nil || !strings.EqualFold(resolved, dir) {
			return invalid
		}
	}
	pv := privval.LoadFilePV(c.PrivValidatorKeyFile(), c.PrivValidatorStateFile())
	pk, err := pv.GetPubKey()
	if err != nil || !pk.Equals(g.Validators[i].PubKey) {
		return invalid
	}
	nk, err := p2p.LoadNodeKey(c.NodeKeyFile())
	if err != nil || string(nk.ID()) != t.IDs[i] {
		return invalid
	}
	store, err := db.NewGoLevelDB("ledger", filepath.Join(c.RootDir, "application"))
	if err != nil {
		return err
	}
	defer func() { err = errors.Join(err, store.Close()) }()
	app, err := ledger.OpenNetwork(store, signer, t.Chain, false)
	if err != nil {
		return err
	}
	peers := map[string]bool{}
	for j, id := range t.IDs {
		if j != i {
			peers[id] = true
		}
	}
	logger := log.NewFilter(log.NewTMLogger(log.NewSyncWriter(os.Stderr)), log.AllowError())
	n, err := node.NewNode(c, pv, nk, proxy.NewLocalClientCreator(&localApp{app, peers}),
		func() (*types.GenesisDoc, error) { return g, nil }, cfg.DefaultDBProvider, node.DefaultMetricsProvider(c.Instrumentation), logger)
	if err != nil {
		return err
	}
	if err = n.Start(); err != nil {
		return err
	}
	done := make(chan struct{})
	go func() { _, _ = bufio.NewReader(os.Stdin).ReadString('\n'); close(done) }()
	sig := make(chan os.Signal, 1)
	signal.Notify(sig, os.Interrupt)
	defer signal.Stop(sig)
	select {
	case <-done:
	case <-sig:
	case <-time.After(300 * time.Second):
	}
	if err = n.Stop(); err != nil {
		return err
	}
	n.Wait()
	return nil
}

func run(args []string) error {
	if len(args) < 2 || !networkID.MatchString(args[1]) {
		return invalid
	}
	root, err := filepath.Abs(filepath.Join("../.local", args[1]))
	if err != nil {
		return err
	}
	resolved, err := filepath.EvalSymlinks(root)
	if err != nil || !strings.EqualFold(root, resolved) {
		return invalid
	}
	t := topology{Chain: args[1]}
	if args[0] == "init" && len(args) == 3+2*count {
		for i := range t.Ports {
			t.Ports[i], err = strconv.Atoi(args[i+3])
			if err != nil {
				return err
			}
		}
		return initialize(root, t, args[2])
	}
	if args[0] != "run" || len(args) != 4 {
		return invalid
	}
	i, err := strconv.Atoi(args[2])
	if err != nil {
		return err
	}
	data, err := os.ReadFile(filepath.Join(root, "topology.json"))
	if err != nil || ledger.Hash(data) != args[3] || json.Unmarshal(data, &t) != nil || t.Chain != args[1] {
		return invalid
	}
	return serve(root, t, i)
}

func main() {
	if err := run(os.Args[1:]); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
