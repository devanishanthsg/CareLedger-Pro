import json
import os
import unittest
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from wire import cj, decode, fixture, message, un64


class Wire(unittest.TestCase):
    def test_python_fixture(self):
        self.assertEqual(cj(fixture()) + b"\n", Path("tests/fixtures/public.json").read_bytes())

    def test_go_signature(self):
        raw = Path(os.environ["CLP_TEST_OUTPUT"]).read_bytes()
        tx = decode(raw)
        expected = fixture()
        self.assertEqual(raw.decode(), expected["signed"])
        public = Ed25519PublicKey.from_public_bytes(un64(expected["public_key"], 32))
        signature = un64(tx["signature"], 64)
        public.verify(signature, message(tx))
        with self.assertRaises(InvalidSignature):
            public.verify(signature, message(tx) + b"x")

    def test_canonical(self):
        special = fixture()["special"].encode()
        self.assertEqual(decode(special)["z"][-1]["a"], '<&>/"\\')
        self.assertEqual(special, cj(json.loads(special)))

    def test_invalid(self):
        for raw in (b'{"a":1,"a":2}', b'{"a":-0}', b'{"a":1.5}', b'{"a":1e1}',
                    b'{"a":9007199254740992}', b'{"a":null}', b'{"a":"\xff"}',
                    b'{"a":"\\u003c"}', b'{"a":"\\/"}', b'{"a":01}', b'{"Upper":0}',
                    b'{}\n', b'{}{}', b'\xef\xbb\xbf{}', b'{"z":1,"a":2}',
                    '{"a":"é"}'.encode(), b'{"a":"\\n"}', b" " * 4097):
            with self.subTest(raw=raw[:50]), self.assertRaises(ValueError):
                decode(raw)

    def test_encoding(self):
        for s in ("AA", "A"*85+"B", "A"*86+"==", "A"*85+"/"):
            with self.assertRaises(ValueError):
                un64(s, 64)


if __name__ == "__main__":
    unittest.main()
