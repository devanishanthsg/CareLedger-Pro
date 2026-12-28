// Offline C22 fixture validation only. Separate from N09-A ledger acceptance.
package c22

import (
	"bytes"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"os"
	"regexp"
	"testing"
	"time"
)

var uuid = regexp.MustCompile("^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")

func id(v any) bool {
	s, ok := v.(string)
	return ok && uuid.MatchString(s)
}

func evidence(raw []byte) bool {
	if len(raw) > 4096 {
		return false
	}
	d := json.NewDecoder(bytes.NewReader(raw))
	d.UseNumber()
	var m map[string]any
	if d.Decode(&m) != nil || len(m) != 14 {
		return false
	}
	for _, k := range []string{"audit_event_id", "audit_schema_version", "event_ordinal", "event_type", "actor_type", "actor_id", "hospital_id", "resource_type", "resource_id", "outcome", "occurred_at", "request_id", "reason_code", "metadata"} {
		if _, ok := m[k]; !ok {
			return false
		}
	}
	// Exact byte equality rejects duplicate keys, whitespace and alternate numeric spelling.
	encoded, err := json.Marshal(m)
	if err != nil || !bytes.Equal(encoded, raw) {
		return false
	}
	number, ok := m["event_ordinal"].(json.Number)
	if !ok {
		return false
	}
	ordinal, err := number.Int64()
	if err != nil || ordinal < 1 || ordinal > 9007199254740991 || m["audit_schema_version"] != json.Number("1") {
		return false
	}
	if !id(m["audit_event_id"]) || !id(m["request_id"]) || !id(m["resource_id"]) || m["resource_type"] != "USER" || m["outcome"] != "SUCCESS" {
		return false
	}
	stamp, _ := m["occurred_at"].(string)
	const layout = "2006-01-02T15:04:05.000Z"
	instant, err := time.Parse(layout, stamp)
	if err != nil || instant.Year() < 1000 || instant.Format(layout) != stamp {
		return false
	}
	meta, ok := m["metadata"].(map[string]any)
	if !ok {
		return false
	}
	switch m["actor_type"] {
	case "SYSTEM":
		return m["event_type"] == "AUTH_ADMIN_BOOTSTRAP" && m["actor_id"] == nil && m["hospital_id"] == nil && m["reason_code"] == "INITIAL_SETUP" && len(meta) == 0
	case "ADMIN":
		if m["hospital_id"] != nil {
			return false
		}
	case "HOSPITAL_USER", "HOSPITAL_SERVICE":
		if !id(m["hospital_id"]) {
			return false
		}
	default:
		return false
	}
	return m["event_type"] == "AUTH_LOGOUT" && m["actor_id"] == m["resource_id"] && m["reason_code"] == "USER_REQUEST" && len(meta) == 2 && meta["scope"] == "ACCOUNT" && meta["initiator"] == "SELF"
}

func TestC22(t *testing.T) {
	var fixtures struct {
		Positive []map[string]json.RawMessage
		Invalid  []map[string]json.RawMessage
	}
	raw, err := os.ReadFile("../../docs/n05-c-c22-vectors.json")
	if err != nil || json.Unmarshal(raw, &fixtures) != nil || len(fixtures.Positive) != 3 || len(fixtures.Invalid) != 12 {
		t.Fatal("fixture inventory")
	}
	cases := map[string][]byte{}
	for _, v := range fixtures.Positive {
		var name, wire, want string
		if json.Unmarshal(v["id"], &name) != nil || json.Unmarshal(v["cj1_utf8"], &wire) != nil || json.Unmarshal(v["sha256_hex"], &want) != nil {
			t.Fatal("fixture")
		}
		digest := sha256.Sum256([]byte("CLP/AUDIT/1\x00" + wire))
		if !evidence([]byte(wire)) || hex.EncodeToString(digest[:]) != want {
			t.Fatal(name)
		}
		cases[name] = []byte(wire)
	}
	for _, v := range fixtures.Invalid {
		var name, base, insert string
		var at, n int
		if json.Unmarshal(v["id"], &name) != nil || json.Unmarshal(v["base"], &base) != nil || json.Unmarshal(v["offset"], &at) != nil || json.Unmarshal(v["delete_bytes"], &n) != nil || json.Unmarshal(v["insert_hex"], &insert) != nil {
			t.Fatal("mutation")
		}
		original := cases[base]
		data, err := hex.DecodeString(insert)
		if err != nil || at < 0 || n < 0 || at > len(original) || n > len(original)-at {
			t.Fatal(name)
		}
		changed := bytes.Join([][]byte{original[:at], data, original[at+n:]}, nil)
		if evidence(changed) {
			t.Fatal(name)
		}
	}
	t.Log("3 valid digests including nullable fields, 12 invalid inputs rejected")
}
