package main

import (
	"context"
	"encoding/base64"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"careledger.local/feasibility/internal/ledger"
	db "github.com/cometbft/cometbft-db"
	abci "github.com/cometbft/cometbft/abci/types"
)

func TestFourHomes(t *testing.T) {
	root := t.TempDir()
	plan := topology{Chain: "clp-b-0000000000000000"}
	for i := range plan.Ports {
		plan.Ports[i] = 30000 + i
	}
	pub := base64.RawURLEncoding.EncodeToString(make([]byte, 32))
	if err := initialize(root, plan, pub); err != nil {
		t.Fatal(err)
	}
	if initialize(root, plan, pub) == nil {
		t.Fatal("reinitialized existing home")
	}
	b, err := os.ReadFile(filepath.Join(root, "topology.json"))
	if err != nil || json.Unmarshal(b, &plan) != nil {
		t.Fatal("topology")
	}
	paths := map[string]bool{}
	for i := 0; i < count; i++ {
		c, err := plan.config(root, i)
		if err != nil {
			t.Fatal(err)
		}
		if c.RPC.Unsafe || c.P2P.PexReactor || !c.FilterPeers || c.P2P.Seeds != "" || c.Instrumentation.Prometheus ||
			!strings.HasPrefix(c.RPC.ListenAddress, "tcp://127.0.0.1:") || !strings.HasPrefix(c.P2P.ListenAddress, "tcp://127.0.0.1:") ||
			strings.Count(c.P2P.PersistentPeers, "@127.0.0.1:") != 3 || strings.Contains(c.P2P.PersistentPeers, plan.IDs[i]) {
			t.Fatal("listener or peer configuration")
		}
		for _, p := range []string{c.DBDir(), c.PrivValidatorStateFile(), c.NodeKeyFile(), c.PrivValidatorKeyFile(), filepath.Join(c.RootDir, "application")} {
			if paths[p] {
				t.Fatal("shared path")
			}
			paths[p] = true
		}
		_, key, err := genesis(c, plan)
		if err != nil || key != pub {
			t.Fatal("genesis")
		}
		altered := plan
		altered.Genesis = "altered"
		if _, _, err = genesis(c, altered); err == nil {
			t.Fatal("accepted genesis drift")
		}
		d, err := db.NewGoLevelDB("ledger", filepath.Join(c.RootDir, "application"))
		if err != nil {
			t.Fatal(err)
		}
		if _, err = ledger.OpenNetwork(d, key, plan.Chain, false); err != nil {
			t.Fatal(err)
		}
		if _, err = ledger.Open(d, key, false); err == nil {
			t.Fatal("cross-chain reuse")
		}
		if err = d.Close(); err != nil {
			t.Fatal(err)
		}
	}
	other := plan
	other.IDs[0] = plan.IDs[1]
	if _, err := other.config(root, 0); err == nil {
		t.Fatal("duplicate peers")
	}
	plan.Ports[2] = plan.Ports[1]
	if _, err := plan.config(root, 1); err == nil {
		t.Fatal("duplicate ports")
	}
}

func TestPeerFilter(t *testing.T) {
	a := localApp{allowed: map[string]bool{"member": true}}
	for path, ok := range map[string]bool{"addr/127.0.0.1:27001": true, "addr/192.0.2.1:27001": false, "id/member": true, "id/unknown": false} {
		r, err := a.Query(context.Background(), &abci.RequestQuery{Path: "/p2p/filter/" + path})
		if err != nil || (r.Code == 0) != ok {
			t.Fatal("peer filter", path)
		}
	}
}
