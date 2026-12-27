package ledger

import (
	"bytes"
	"context"
	"crypto/ed25519"
	"encoding/hex"
	"encoding/json"
	"fmt"
	db "github.com/cometbft/cometbft-db"
	abci "github.com/cometbft/cometbft/abci/types"
	"os"
	"strings"
	"testing"
)

// Public test vector only. Never load this seed in the node.
func key() ed25519.PrivateKey {
	seed := make([]byte, 32)
	for i := range seed {
		seed[i] = byte(i)
	}
	return ed25519.NewKeyFromSeed(seed)
}
func fresh() State {
	return State{Key: b64.EncodeToString(key().Public().(ed25519.PublicKey)), Events: []Object{}}
}
func id(i int) string   { return fmt.Sprintf("00000000-0000-4000-8000-%012x", i) }
func h(s string) string { return Hash([]byte("N09-A synthetic " + s)) }
func tx(n int) Object {
	p := Object{"session_id": id(1), "model_version": n, "model_hash": h(fmt.Sprintf("model %d", n)), "feature_contract_hash": h("features"), "training_config_hash": h("config")}
	kind := Init
	if n == 0 {
		p["initial_model_id"] = id(10)
		p["model_format_version"] = 1
		p["target_rounds"] = 5
		p["required_participants"] = 3
	} else {
		kind = Round
		p["round_id"] = id(100 + n)
		p["round_number"] = n
		p["base_model_id"] = id(9 + n)
		p["base_model_hash"] = h(fmt.Sprintf("model %d", n-1))
		p["result_model_id"] = id(10 + n)
		p["submission_count"] = 3
		p["manifest_version"] = 1
		p["manifest_hash"] = h(fmt.Sprintf("manifest %d", n))
		p["merkle_root"] = h(fmt.Sprintf("root %d", n))
	}
	return Object{"transaction_version": 1, "signer_id": Signer, "event_type": kind, "event_id": id(200 + n), "sequence": n + 1, "chain_id": Chain, "payload": p}
}
func signed(m Object) []byte {
	m["signature"] = b64.EncodeToString(ed25519.Sign(key(), Signing(m)))
	return Encode(m)
}
func TestInteroperability(t *testing.T) {
	data, err := os.ReadFile("../../tests/fixtures/public.json")
	if err != nil {
		t.Fatal(err)
	}
	var f map[string]string
	if json.Unmarshal(data, &f) != nil {
		t.Fatal("fixture")
	}
	m := tx(0)
	logical := tx(0)
	delete(logical, "sequence")
	delete(logical, "signer_id")
	special := Object{"a": 1, "z": []any{true, false, -1, 0, MaxSafe, Object{"a": "<&>/\"\\"}}}
	for k, v := range map[string]string{"special": string(Encode(special)), "logical": string(Encode(logical)), "unsigned": string(Encode(m)), "digest": Digest(m), "message_hex": hex.EncodeToString(Signing(m)), "public_key": fresh().Key} {
		if f[k] != v {
			t.Fatal(k)
		}
	}
	raw := signed(m)
	if f["signed"] != string(raw) || Hash(raw) != f["tx_hash"] {
		t.Fatal("signed bytes")
	}
	if _, why := fresh().Apply([]byte(f["signed"]), 1); why != "" {
		t.Fatal(why)
	}
	if out := os.Getenv("CLP_TEST_OUTPUT"); out != "" {
		if err := os.WriteFile(out, raw, 0600); err != nil {
			t.Fatal(err)
		}
	}
}
func TestRejectWire(t *testing.T) {
	for _, s := range []string{"{\"a\":1,\"a\":1}", "{\"a\":1.0}", "{\"a\":1e2}", "{\"a\":-0}", "{\"a\":01}", "{\"a\":9007199254740992}", "{\"a\":null}", "{\"a\":\"é\"}", "{\"a\":\"\\u003c\"}", "{\"a\":\"\\/\"}", "{\"a\":\"\\n\"}", "{}\n", "{}{}", "{\"z\":1,\"a\":2}", "{\"A\":1}", "\xef\xbb\xbf{}", "{\"a\":\"\xff\"}", "{\"a\":" + strings.Repeat("[", 14) + "0" + strings.Repeat("]", 14) + "}"} {
		if _, err := Decode([]byte(s)); err == nil {
			t.Fatalf("accepted %q", s)
		}
	}
}
func accept(t *testing.T, s State, n int) State {
	t.Helper()
	next, why := s.Apply(signed(tx(n)), int64(n+1))
	if why != "" {
		t.Fatal(why)
	}
	return next
}
func TestTargetRounds(t *testing.T) {
	for _, tc := range []struct {
		target int
		valid  bool
	}{
		{0, false}, {1, true}, {50, true}, {51, true}, {100, true}, {101, false},
	} {
		t.Run(fmt.Sprint(tc.target), func(t *testing.T) {
			initial := fresh()
			m := tx(0)
			m["payload"].(Object)["target_rounds"] = tc.target
			next, why := initial.Apply(signed(m), 1)
			if !tc.valid {
				if why != "initial" || !bytes.Equal(next.AppHash(), initial.AppHash()) {
					t.Fatalf("invalid target changed state or returned %q", why)
				}
				return
			}
			if why != "" || len(next.Events) != 1 {
				t.Fatalf("expected one initialization, got %q", why)
			}
			payload := next.Events[0]["tx"].(Object)["payload"].(Object)
			if num(payload, "target_rounds") != int64(tc.target) {
				t.Fatal("accepted target was altered")
			}
			if tc.target == 1 {
				last := accept(t, next, 1)
				before := last.AppHash()
				beyond, reason := last.Apply(signed(tx(2)), 3)
				if reason != "target" || !bytes.Equal(beyond.AppHash(), before) {
					t.Fatalf("round beyond target changed state or returned %q", reason)
				}
			}
		})
	}
}

func TestRules(t *testing.T) {
	s := accept(t, fresh(), 0)
	tests := []struct {
		name, k string
		v       any
		why     string
	}{
		{"version", "transaction_version", 2, "envelope"}, {"chain", "chain_id", "other", "chain"}, {"signer", "signer_id", "other", "signer"},
		{"unknown", "extra", 1, "envelope"}, {"missing", "event_id", nil, "envelope"}, {"uuid", "event_id", "bad", "envelope"},
		{"audit", "event_type", "AUDIT_CHECKPOINT_COMMITTED", "unsupported"}, {"stale", "sequence", 1, "sequence"}, {"skip", "sequence", 3, "sequence"},
		{"hash", "p.model_hash", "ABC", "payload"}, {"base", "p.base_model_hash", h("other"), "base"}, {"baseID", "p.base_model_id", id(99), "base"},
		{"round", "p.round_number", 2, "progress"}, {"versionStep", "p.model_version", 0, "progress"}, {"features", "p.feature_contract_hash", h("other"), "profile"},
		{"config", "p.training_config_hash", h("other"), "profile"}, {"count", "p.submission_count", 2, "participants"},
		{"modelReuse", "p.result_model_id", id(10), "model_reuse"}, {"payloadExtra", "p.other", true, "round"},
		{"manifest", "p.manifest_version", 2, "round"}, {"missingSession", "p.session_id", id(7), "session_missing"},
	}
	for _, v := range tests {
		t.Run(v.name, func(t *testing.T) {
			m := tx(1)
			o := m
			k := v.k
			if strings.HasPrefix(k, "p.") {
				o = m["payload"].(Object)
				k = k[2:]
			}
			if v.v == nil {
				delete(o, k)
			} else {
				o[k] = v.v
			}
			before := s.AppHash()
			got, why := s.Apply(signed(m), 2)
			if why != v.why || !bytes.Equal(got.AppHash(), before) {
				t.Fatalf("%s want %s", why, v.why)
			}
		})
	}
	for _, sig := range []string{"AA", strings.Repeat("A", 86), strings.Repeat("A", 85) + "B", strings.Repeat("A", 86) + "=="} {
		m := tx(1)
		m["signature"] = sig
		if _, why := s.Apply(Encode(m), 2); why != "signature" {
			t.Fatal(why)
		}
	}
	if _, why := s.Apply(make([]byte, 4097), 2); why != "CJ1" {
		t.Fatal(why)
	}
	if _, why := s.Apply(signed(tx(0)), 2); why != "duplicate" {
		t.Fatal(why)
	}
	m := tx(0)
	m["payload"].(Object)["target_rounds"] = 1
	if _, why := s.Apply(signed(m), 2); why != "conflict" {
		t.Fatal(why)
	}
	m["event_id"] = id(700)
	m["sequence"] = 2
	m["payload"].(Object)["initial_model_id"] = id(701)
	if _, why := s.Apply(signed(m), 2); why != "session_reuse" {
		t.Fatal(why)
	}
	s = accept(t, s, 1)
	m = tx(2)
	m["payload"].(Object)["round_id"] = id(101)
	if _, why := s.Apply(signed(m), 3); why != "round_reuse" {
		t.Fatal(why)
	}
	for i := 2; i <= 5; i++ {
		s = accept(t, s, i)
	}
	if _, why := s.Apply(signed(tx(6)), 7); why != "target" {
		t.Fatal(why)
	}
}
func TestCommitBoundary(t *testing.T) {
	ctx := context.Background()
	store := db.NewMemDB()
	defer store.Close()
	a, err := Open(store, fresh().Key, true)
	if err != nil {
		t.Fatal(err)
	}
	raw := signed(tx(0))
	invalid := tx(1)
	invalid["sequence"] = 8
	batch := [][]byte{raw, signed(invalid), signed(tx(1))}
	before := a.read().AppHash()
	chk, _ := a.CheckTx(ctx, &abci.RequestCheckTx{Tx: raw})
	prep, _ := a.PrepareProposal(ctx, &abci.RequestPrepareProposal{Height: 1, MaxTxBytes: 10000, Txs: batch})
	proc, _ := a.ProcessProposal(ctx, &abci.RequestProcessProposal{Height: 1, Txs: batch})
	ok, _ := a.ProcessProposal(ctx, &abci.RequestProcessProposal{Height: 1, Txs: prep.Txs})
	if chk.Code != 0 || len(prep.Txs) != 2 || proc.Status != abci.ResponseProcessProposal_REJECT || ok.Status != abci.ResponseProcessProposal_ACCEPT {
		t.Fatal("proposal")
	}
	block, e := a.FinalizeBlock(ctx, &abci.RequestFinalizeBlock{Height: 1, Txs: batch})
	if e != nil || block.TxResults[1].Code == 0 || block.TxResults[0].Code != 0 || block.TxResults[2].Code != 0 {
		t.Fatal("execution")
	}
	query, _ := a.Query(ctx, &abci.RequestQuery{Path: "/state"})
	if !bytes.Equal(before, a.read().AppHash()) || !bytes.Equal(query.Value, Encode(fresh().Document())) {
		t.Fatal("premature visibility")
	}
	if _, err = a.Commit(ctx, &abci.RequestCommit{}); err != nil {
		t.Fatal(err)
	}
	again, _ := fresh().Apply(raw, 1)
	again, _ = again.Apply(batch[2], 1)
	if !bytes.Equal(block.AppHash, again.AppHash()) || !bytes.Equal(a.read().AppHash(), again.AppHash()) {
		t.Fatal("determinism")
	}
}
func TestPersistentRestart(t *testing.T) {
	dir := t.TempDir()
	open := func() db.DB {
		d, e := db.NewGoLevelDB("test", dir)
		if e != nil {
			t.Fatal(e)
		}
		return d
	}
	d := open()
	if _, e := Open(d, fresh().Key, false); e == nil {
		t.Fatal("missing state")
	}
	a, e := Open(d, fresh().Key, true)
	if e != nil {
		t.Fatal(e)
	}
	ctx := context.Background()
	b, e := a.FinalizeBlock(ctx, &abci.RequestFinalizeBlock{Height: 1, Txs: [][]byte{signed(tx(0)), signed(tx(1))}})
	if e != nil {
		t.Fatal(e)
	}
	if _, e = a.Commit(ctx, &abci.RequestCommit{}); e != nil {
		t.Fatal(e)
	}
	if e = d.Close(); e != nil {
		t.Fatal(e)
	}
	d = open()
	defer d.Close()
	a, e = Open(d, fresh().Key, false)
	if e != nil || a.read().Height != 1 || !bytes.Equal(a.read().AppHash(), b.AppHash) {
		t.Fatal("reload")
	}
	if _, why := a.read().Apply(signed(tx(1)), 2); why != "duplicate" {
		t.Fatal("replay")
	}
	accept(t, a.read(), 2)
	if e = d.SetSync(stateKey, []byte("damaged")); e != nil {
		t.Fatal(e)
	}
	if _, e = Open(d, fresh().Key, false); e == nil {
		t.Fatal("corrupt state")
	}
}

// Exercise the authoritative execution boundary without bypassing a live node's
// normal mempool and proposal checks. Only the block cursor may change.
func TestRejectedBlock(t *testing.T) {
	ctx := context.Background()
	d := db.NewMemDB()
	defer d.Close()
	a, e := Open(d, fresh().Key, true)
	if e != nil {
		t.Fatal(e)
	}
	if _, e = a.FinalizeBlock(ctx, &abci.RequestFinalizeBlock{Height: 1, Txs: [][]byte{signed(tx(0)), signed(tx(1))}}); e != nil {
		t.Fatal(e)
	}
	if _, e = a.Commit(ctx, &abci.RequestCommit{}); e != nil {
		t.Fatal(e)
	}
	before := a.read().AppHash()
	invalid := tx(2)
	invalid["signature"] = b64.EncodeToString(make([]byte, 64))
	wrong := tx(2)
	wrong["chain_id"] = "another"
	replay := tx(1)
	replay["sequence"] = 3
	base := tx(2)
	base["payload"].(Object)["base_model_id"] = id(10)
	count := tx(2)
	count["payload"].(Object)["submission_count"] = 2
	skip := tx(2)
	skip["sequence"] = 4
	txs := [][]byte{Encode(invalid), signed(wrong), signed(tx(1)), signed(replay), signed(base), signed(count), signed(skip)}
	b, e := a.FinalizeBlock(ctx, &abci.RequestFinalizeBlock{Height: 2, Txs: txs})
	if e != nil || len(b.TxResults) != len(txs) {
		t.Fatal("finalize rejected batch", e)
	}
	for i, want := range []string{"signature", "chain", "duplicate", "duplicate", "base", "participants", "sequence"} {
		if b.TxResults[i].Code == 0 || b.TxResults[i].Log != want {
			t.Fatal("unexpected execution outcome", i)
		}
	}
	if _, e = a.Commit(ctx, &abci.RequestCommit{}); e != nil {
		t.Fatal(e)
	}
	if !bytes.Equal(before, a.read().AppHash()) || a.read().Height != 2 {
		t.Fatal("invalid block affected business state")
	}
	accept(t, a.read(), 2)
}
