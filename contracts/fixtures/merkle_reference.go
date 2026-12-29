// Independent reference for one fixed synthetic vector. Run from the repository root.
package main

import (
	"bytes"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"os"
)

type object = map[string]any

func digest(parts ...[]byte) []byte {
	h := sha256.New()
	for _, part := range parts {
		h.Write(part)
	}
	return h.Sum(nil)
}

// The fixed objects contain only validated-by-construction ASCII strings and small ints.
func canonical(obj object) string {
	var buf bytes.Buffer
	enc := json.NewEncoder(&buf)
	enc.SetEscapeHTML(false)
	if err := enc.Encode(obj); err != nil {
		panic(err)
	}
	return string(bytes.TrimSuffix(buf.Bytes(), []byte{10}))
}

func id(kind, number int) string {
	return fmt.Sprintf("%d0000000-0000-4000-8000-%012d", kind, number)
}

func vector() object {
	hx := hex.EncodeToString
	context := object{
		"manifest_version": 1, "session_id": id(3, 1), "round_id": id(4, 1),
		"round_number": 1, "submission_count": 3,
		"base_model_hash":       hx(digest([]byte("synthetic-base"))),
		"feature_contract_hash": hx(digest([]byte("synthetic-features"))),
		"training_config_hash":  hx(digest([]byte("synthetic-config"))),
	}
	entries := []object{}
	names := []string{}
	encodings := []string{}
	leaves := [][]byte{}
	for i := 1; i <= 3; i++ {
		entry := object{
			"hospital_id": id(0, i), "update_id": id(1, i), "submission_id": id(2, i),
			"sample_count":  10 * i,
			"artifact_hash": hx(digest([]byte(fmt.Sprintf("synthetic-artifact-%d", i)))),
		}
		names = append(names, id(0, i))
		entries = append(entries, entry)
		encodings = append(encodings, canonical(entry))
		leaves = append(leaves, digest([]byte{0}, []byte(canonical(entry))))
	}
	manifest := object{"entries": entries}
	for k, v := range context {
		manifest[k] = v
	}
	raw := canonical(manifest)
	ctx := canonical(context)
	a, b, c := leaves[0], leaves[1], leaves[2]
	p12 := digest([]byte{1}, a, b)
	p33 := digest([]byte{1}, c, c)
	tree := digest([]byte{1}, p12, p33)
	root := digest([]byte{2}, []byte(ctx), tree)
	proof := func(i int, first string, x []byte, second string, y []byte) object {
		return object{
			"proof_version": 1, "leaf_index": i, "update_id": id(1, i+1), "context": context,
			"leaf": entries[i], "tree_root": hx(tree), "committed_root": hx(root),
			"siblings": []object{{"position": first, "hash": hx(x)}, {"position": second, "hash": hx(y)}},
		}
	}
	return object{
		"synthetic": true, "sample_limit": 100, "enrolled": names,
		"entry_cj1": encodings, "context_cj1": ctx, "manifest_cj1": raw,
		"manifest_digest": hx(digest([]byte("CLP/MANIFEST/1\x00"), []byte(raw))),
		"leaves":          []string{hx(a), hx(b), hx(c)}, "p12": hx(p12), "p33": hx(p33),
		"tree_root": hx(tree), "committed_root": hx(root),
		"proofs": []object{proof(0, "RIGHT", b, "RIGHT", p33),
			proof(1, "LEFT", a, "RIGHT", p33), proof(2, "RIGHT", c, "LEFT", p12)},
	}
}

func main() {
	data, err := json.MarshalIndent(vector(), "", "  ")
	if err != nil {
		panic(err)
	}
	data = append(data, 10)
	const path = "contracts/fixtures/merkle-v1.json"
	if len(os.Args) == 2 && os.Args[1] == "-create" {
		f, err := os.OpenFile(path, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0644)
		if err != nil {
			panic(err)
		}
		if _, err = f.Write(data); err != nil {
			panic(err)
		}
		if err = f.Close(); err != nil {
			panic(err)
		}
	}
	actual, err := os.ReadFile(path)
	if err != nil || !bytes.Equal(data, actual) {
		panic("golden fixture mismatch")
	}
	fmt.Println("Independent Go vector matched including all three proof paths")
}
