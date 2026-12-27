// One isolated development validator. The parent process owns stdin.
package main

import (
	"bufio"
	"errors"
	"fmt"
	"os"
	"os/signal"
	"path/filepath"
	"strconv"
	"time"

	"careledger.local/feasibility/internal/ledger"
	"encoding/json"
	db "github.com/cometbft/cometbft-db"
	cfg "github.com/cometbft/cometbft/config"
	"github.com/cometbft/cometbft/libs/log"
	"github.com/cometbft/cometbft/node"
	"github.com/cometbft/cometbft/p2p"
	"github.com/cometbft/cometbft/privval"
	"github.com/cometbft/cometbft/proxy"
	"github.com/cometbft/cometbft/types"
)

func run() error {
	if len(os.Args) != 4 {
		return errors.New("usage: careledger-node init|run rpcPort p2pPort")
	}
	home, err := filepath.Abs("../.local/chain")
	if err != nil {
		return err
	}
	create := os.Args[1] == "init"
	if !create && os.Args[1] != "run" {
		return errors.New("unknown operation")
	}
	c := cfg.DefaultConfig().SetRoot(home)
	for i, field := range []*string{&c.RPC.ListenAddress, &c.P2P.ListenAddress} {
		n, e := strconv.Atoi(os.Args[i+2])
		if e != nil || n < 1024 || n > 65535 {
			return errors.New("port")
		}
		*field = fmt.Sprintf("tcp://127.0.0.1:%d", n)
	}
	c.Moniker = "careledger-single"
	c.P2P.PexReactor = false
	c.P2P.Seeds = ""
	c.P2P.PersistentPeers = ""
	c.P2P.MaxNumInboundPeers = 0
	c.P2P.MaxNumOutboundPeers = 0
	c.RPC.Unsafe = false
	c.RPC.GRPCListenAddress = ""
	c.RPC.PprofListenAddress = ""
	c.Instrumentation.Prometheus = false
	c.Consensus.CreateEmptyBlocks = false
	c.Consensus.TimeoutCommit = 600 * time.Millisecond
	c.Mempool.MaxTxBytes = 4096
	c.Mempool.Size = 64
	c.Mempool.MaxTxsBytes = 262144
	if err = c.ValidateBasic(); err != nil {
		return err
	}
	if create {
		for _, dir := range []string{"config", "data", "application"} {
			if err = os.Mkdir(filepath.Join(home, dir), 0700); err != nil {
				return err
			}
		}
		pub, e := os.ReadFile(filepath.Join(home, "coordinator.pub"))
		if e != nil {
			return e
		}
		pv := privval.GenFilePV(c.PrivValidatorKeyFile(), c.PrivValidatorStateFile())
		pv.Save()
		key, e := pv.GetPubKey()
		if e != nil {
			return e
		}
		if _, e = p2p.LoadOrGenNodeKey(c.NodeKeyFile()); e != nil {
			return e
		}
		g := types.GenesisDoc{GenesisTime: time.Now().UTC(), ChainID: ledger.Chain, InitialHeight: 1,
			Validators:      []types.GenesisValidator{{PubKey: key, Power: 10, Name: "sole-dev"}},
			ConsensusParams: types.DefaultConsensusParams(),
			AppState:        ledger.Encode(ledger.Object{"signer_id": ledger.Signer, "public_key": string(pub)})}
		if e = g.ValidateAndComplete(); e != nil {
			return e
		}
		if e = g.SaveAs(c.GenesisFile()); e != nil {
			return e
		}
	}
	g, e := types.GenesisDocFromFile(c.GenesisFile())
	if e != nil {
		return e
	}
	var auth map[string]string
	if g.ChainID != ledger.Chain || len(g.Validators) != 1 || json.Unmarshal(g.AppState, &auth) != nil || auth["signer_id"] != ledger.Signer {
		return errors.New("invalid dev genesis")
	}
	store, e := db.NewGoLevelDB("ledger", filepath.Join(home, "application"))
	if e != nil {
		return e
	}
	defer store.Close()
	app, e := ledger.Open(store, auth["public_key"], create)
	if e != nil || create {
		return e
	}
	pv := privval.LoadFilePV(c.PrivValidatorKeyFile(), c.PrivValidatorStateFile())
	pub, e := pv.GetPubKey()
	if e != nil || !pub.Equals(g.Validators[0].PubKey) {
		return errors.New("unexpected validator")
	}
	netKey, e := p2p.LoadNodeKey(c.NodeKeyFile())
	if e != nil {
		return e
	}
	n, e := node.NewNode(c, pv, netKey, proxy.NewLocalClientCreator(app), node.DefaultGenesisDocProviderFunc(c), cfg.DefaultDBProvider, node.DefaultMetricsProvider(c.Instrumentation), log.NewTMLogger(log.NewSyncWriter(os.Stderr)))
	if e != nil {
		return e
	}
	if e = n.Start(); e != nil {
		return e
	}
	done := make(chan struct{})
	go func() { bufio.NewReader(os.Stdin).ReadString('\n'); close(done) }()
	sig := make(chan os.Signal, 1)
	signal.Notify(sig, os.Interrupt)
	select {
	case <-done:
	case <-sig:
	case <-time.After(180 * time.Second):
	}
	if e = n.Stop(); e != nil {
		return e
	}
	n.Wait()
	return nil
}
func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
