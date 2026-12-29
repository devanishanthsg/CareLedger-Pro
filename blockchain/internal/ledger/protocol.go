package ledger

import (
	"crypto/ed25519"
	"crypto/sha256"
	"encoding/json"
	"regexp"
	"strings"
)

const Chain = "careledger-dev"
const Signer = "coordinator-dev"
const Init = "SESSION_INITIALIZED"
const Round = "ROUND_MODEL_COMMITTED"

var uuid = regexp.MustCompile("^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")
var digest = regexp.MustCompile("^[a-f0-9]{64}$")

func fields(m Object, names string) bool {
	keys := strings.Fields(names)
	if len(m) != len(keys) {
		return false
	}
	for _, k := range keys {
		if _, ok := m[k]; !ok {
			return false
		}
	}
	return true
}
func str(m Object, k string) string { v, _ := m[k].(string); return v }
func num(m Object, k string) int64 {
	n, ok := m[k].(json.Number)
	if !ok {
		return -1
	}
	i, _ := n.Int64()
	return i
}
func matches(m Object, keys string, re *regexp.Regexp) bool {
	for _, k := range strings.Fields(keys) {
		if !re.MatchString(str(m, k)) {
			return false
		}
	}
	return true
}

// The short development chain stores the accepted log in sequence order.
// Latest model, signer cursor and identity indexes are projections of this log.
type State struct {
	network string
	Key     string
	Height  int64
	Events  []Object
}

// The original prototype (including its retained snapshots) uses Chain.
func (s State) chainID() string {
	if s.network == "" {
		return Chain
	}
	return s.network
}

func (s State) Document() Object {
	return Object{"version": 1, "chain_id": s.chainID(), "signer_id": Signer, "public_key": s.Key, "sequence": len(s.Events), "events": s.Events}
}
func (s State) AppHash() []byte {
	x := sha256.Sum256(Domain("CLP/STATE/1", s.Document()))
	return x[:]
}

// Apply has no effects on the receiver or previously published slices.
func (s State) Apply(raw []byte, height int64) (State, string) {
	tx, err := Decode(raw)
	if err != nil {
		return s, "CJ1"
	}
	if !fields(tx, "transaction_version chain_id event_id event_type signer_id sequence payload signature") || num(tx, "transaction_version") != 1 || !uuid.MatchString(str(tx, "event_id")) {
		return s, "envelope"
	}
	if str(tx, "chain_id") != s.chainID() {
		return s, "chain"
	}
	if str(tx, "signer_id") != Signer {
		return s, "signer"
	}
	pub := rawKey(s.Key, 32)
	sig := rawKey(str(tx, "signature"), 64)
	if pub == nil || sig == nil || !ed25519.Verify(pub, Signing(tx), sig) {
		return s, "signature"
	}
	p, ok := tx["payload"].(Object)
	if !ok || !matches(p, "session_id", uuid) || !matches(p, "model_hash feature_contract_hash training_config_hash", digest) {
		return s, "payload"
	}
	kind := str(tx, "event_type")
	var model string
	switch kind {
	case Init:
		rounds := num(p, "target_rounds")
		if !fields(p, "session_id initial_model_id model_version model_hash feature_contract_hash training_config_hash required_participants target_rounds model_format_version") ||
			num(p, "model_version") != 0 || num(p, "model_format_version") != 1 ||
			num(p, "required_participants") != 3 || rounds < 1 || rounds > 100 {
			return s, "initial"
		}
		model = str(p, "initial_model_id")
	case Round:
		if !fields(p, "session_id round_id round_number base_model_id base_model_hash result_model_id model_version model_hash feature_contract_hash training_config_hash submission_count manifest_version manifest_hash merkle_root") || !matches(p, "round_id base_model_id", uuid) || !matches(p, "base_model_hash manifest_hash merkle_root", digest) || num(p, "manifest_version") != 1 {
			return s, "round"
		}
		if num(p, "submission_count") != 3 {
			return s, "participants"
		}
		model = str(p, "result_model_id")
	default:
		return s, "unsupported"
	}
	if !uuid.MatchString(model) {
		return s, "model_id"
	}
	var latest Object
	var target int64
	id := str(tx, "event_id")
	d := Digest(tx)
	for _, ev := range s.Events {
		prior := ev["tx"].(Object)
		if prior["event_id"] == id {
			if ev["digest"] == d {
				return s, "duplicate"
			}
			return s, "conflict"
		}
		old := prior["payload"].(Object)
		if old["initial_model_id"] == model || old["result_model_id"] == model {
			return s, "model_reuse"
		}
		if kind == Round && old["round_id"] == p["round_id"] {
			return s, "round_reuse"
		}
		if old["session_id"] == p["session_id"] {
			latest = old
			if prior["event_type"] == Init {
				target = num(old, "target_rounds")
			}
		}
	}
	if num(tx, "sequence") != int64(len(s.Events))+1 {
		return s, "sequence"
	}
	if kind == Init {
		if latest != nil {
			return s, "session_reuse"
		}
	} else {
		if latest == nil {
			return s, "session_missing"
		}
		base := latest["initial_model_id"]
		if base == nil {
			base = latest["result_model_id"]
		}
		if p["base_model_id"] != base || p["base_model_hash"] != latest["model_hash"] {
			return s, "base"
		}
		next := num(latest, "model_version") + 1
		if next > target {
			return s, "target"
		}
		if num(p, "round_number") != next || num(p, "model_version") != next {
			return s, "progress"
		}
		if p["feature_contract_hash"] != latest["feature_contract_hash"] || p["training_config_hash"] != latest["training_config_hash"] {
			return s, "profile"
		}
	}
	entry := Object{"height": height, "tx": tx, "digest": d, "tx_hash": Hash(raw)}
	s.Events = append(s.Events[:len(s.Events):len(s.Events)], entry)
	return s, ""
}
