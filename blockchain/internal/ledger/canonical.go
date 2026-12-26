// Package ledger implements the restricted N09-A wire profile and ABCI state machine.
package ledger

import (
	"bytes"
	"crypto/sha256"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"errors"
	"regexp"
	"strconv"
	"unicode/utf8"
)

type Object = map[string]any

const MaxSafe = 9007199254740991

var keyName = regexp.MustCompile("^[a-z][a-z0-9_]*$")
var bad = errors.New("invalid CJ1")

func printable(s string) bool {
	for i := 0; i < len(s); i++ {
		if s[i] < 32 || s[i] > 126 {
			return false
		}
	}
	return true
}

// UseNumber retains the original decimal token. Equality with the one allowed
// serialization also rejects duplicate keys (a map can only emit each once).
func valid(v any, depth int) bool {
	if depth > 12 {
		return false
	}
	switch x := v.(type) {
	case Object:
		for k, y := range x {
			if !keyName.MatchString(k) || !valid(y, depth+1) {
				return false
			}
		}
	case []any:
		for _, y := range x {
			if !valid(y, depth+1) {
				return false
			}
		}
	case string:
		return printable(x)
	case bool:
		return true
	case json.Number:
		i, e := x.Int64()
		return e == nil && i >= -MaxSafe && i <= MaxSafe && strconv.FormatInt(i, 10) == x.String()
	default:
		return false // no nullable fields in these two schemas
	}
	return true
}

// Call only on validated values or locally constructed protocol objects.
func Encode(v any) []byte {
	var b bytes.Buffer
	enc := json.NewEncoder(&b)
	enc.SetEscapeHTML(false)
	if err := enc.Encode(v); err != nil {
		panic(err)
	}
	return bytes.TrimSuffix(b.Bytes(), []byte{10})
}

func Decode(raw []byte) (Object, error) {
	if len(raw) > 4096 || !utf8.Valid(raw) {
		return nil, bad
	}
	d := json.NewDecoder(bytes.NewReader(raw))
	d.UseNumber()
	var m Object
	if d.Decode(&m) != nil || m == nil || !valid(m, 0) || !bytes.Equal(raw, Encode(m)) {
		return nil, bad
	}
	return m, nil
}

func Domain(label string, m Object) []byte {
	return append([]byte(label+"\x00"), Encode(m)...)
}
func Hash(b []byte) string { h := sha256.Sum256(b); return hex.EncodeToString(h[:]) }
func Digest(m Object) string {
	logical := Object{}
	for _, k := range []string{"transaction_version", "chain_id", "event_id", "event_type", "payload"} {
		logical[k] = m[k]
	}
	return Hash(Domain("CLP/EVENT/1", logical))
}
func Signing(m Object) []byte {
	unsigned := Object{}
	for k, v := range m {
		if k != "signature" {
			unsigned[k] = v
		}
	}
	return Domain("CLP/TX-SIGN/1", unsigned)
}

var b64 = base64.RawURLEncoding.Strict()

func rawKey(s string, n int) []byte {
	b, e := b64.DecodeString(s)
	if e != nil || len(b) != n || b64.EncodeToString(b) != s {
		return nil
	}
	return b
}
