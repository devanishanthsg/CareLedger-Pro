package ledger

import (
	"bytes"
	"testing"
)

func TestNetworkReplayAndAuthorization(t *testing.T) {
	initial := fresh()
	initial.network = "clp-b-1111111111111111"
	if _, why := initial.Apply(signed(tx(0)), 1); why != "chain" {
		t.Fatal(why)
	}
	wrong := tx(0)
	wrong["chain_id"] = initial.network
	wrong["signer_id"] = "unknown"
	if _, why := initial.Apply(signed(wrong), 1); why != "signer" {
		t.Fatal(why)
	}
	a, b := initial, initial
	for i := 0; i <= 3; i++ {
		doc := tx(i)
		doc["chain_id"] = initial.network
		raw := signed(doc)
		var x, y string
		a, x = a.Apply(raw, int64(i+1))
		b, y = b.Apply(raw, int64(i+1))
		if x != "" || y != "" || !bytes.Equal(a.AppHash(), b.AppHash()) {
			t.Fatal(x, y)
		}
	}
	if len(initial.Events) != 0 || len(a.Events) != 4 {
		t.Fatal("state mutation")
	}
}
