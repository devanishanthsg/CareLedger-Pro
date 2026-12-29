"""Trusted loopback RPC experiment. Start only via scripts/four.ps1."""
from base64 import b64decode
import http.client
import json
import os
import sys
import time
from urllib.parse import urlencode

from four_runtime import Network, available, clock, logical
from four_wire import experiment, negatives
from probe import closed
from wire import SIGNER, cj, decode, digest, domain, require, sha, sign


class Experiment(Network):
    def rpc(self, i, method, **query):
        self.guard()
        require(i in self.proc, "offline node")
        conn = http.client.HTTPConnection("127.0.0.1", self.ports[2*i], timeout=3)
        try:
            conn.request("GET", "/" + method + "?" + urlencode(query))
            reply = json.loads(conn.getresponse().read(2_000_000))
        finally:
            conn.close()
        if "error" in reply:
            detail = str(reply["error"]).lower()
            if method == "tx" and "not found" in detail:
                return None
            if method == "broadcast_tx_sync":
                if "already exists in cache" in detail:
                    return "cache"
                if "tx too large" in detail:
                    return "oversize"
            raise RuntimeError(f"RPC failure v{i+1} {method} {reply['error']['code']}")
        return reply["result"]

    def start(self, i):
        self.launch(i)

        def ready():
            try:
                self.rpc(i, "health")
                return self.rpc(i, "status")
            except (OSError, http.client.HTTPException):
                return None

        status = self.wait(ready, 25, "startup")
        self.check_listeners()
        node = status["node_info"]
        val = status["validator_info"]
        genesis = self.rpc(i, "genesis")["genesis"]
        require(node["network"] == genesis["chain_id"] == self.name and node["id"] == self.ids[i]
                and val["address"] == list(self.validators)[i]
                and genesis["app_state"] == dict(public_key=self.pub, signer_id=SIGNER)
                and genesis["validators"] == self.genesis["validators"], "wrong network")
        doc, app, h = self.wait(lambda: self.read(i), 8, "initial state")
        self.note("started", validator=i+1, height=h, sequence=doc["sequence"], app=app,
                  version=node["version"], peers=self.rpc(i, "net_info")["n_peers"],
                  syncing=status["sync_info"]["catching_up"], ram=available(),
                  storage=logical(self.root))

    def read(self, i):
        value = self.rpc(i, "abci_query", path='"/state"')["response"]
        info = self.rpc(i, "abci_info")["response"]
        require(int(value.get("code", 0)) == 0 and info["data"] == self.name, "query")
        height = int(value.get("height", 0))
        if height != int(info.get("last_block_height", 0)):
            return None  # A block committed between two reads. Sample again.
        raw = b64decode(value["value"])
        doc = json.loads(raw)
        app = sha(domain("CLP/STATE/1", doc))
        require(raw == cj(doc) and b64decode(info["last_block_app_hash"]).hex() == app
                and doc["chain_id"] == self.name and doc["public_key"] == self.pub
                and doc["signer_id"] == SIGNER and doc["version"] == 1
                and len(doc["events"]) == doc["sequence"], "ABCI state")
        return doc, app, height

    def mesh(self):
        active = {self.ids[i] for i in self.proc}
        for i in self.proc:
            peers = self.rpc(i, "net_info")["peers"] or []
            require(all(p["remote_ip"] == "127.0.0.1" and p["node_info"]["id"] in self.ids
                        for p in peers), "unexpected peer")
            if {p["node_info"]["id"] for p in peers} != active - {self.ids[i]}:
                return False
        return True

    def agree(self, stage, sequence, minimum=1, timeout=40):
        """Require identical current ABCI states at a single height, including empty blocks."""
        def sample():
            if not self.mesh():
                return None
            states = [self.read(i) for i in self.proc]
            if not all(states) or len({s[2] for s in states}) != 1:
                return None
            doc, app, height = states[0]
            require(all(s == states[0] for s in states), "conflicting state at equal height")
            if height < minimum or doc["sequence"] < sequence:
                return None
            require(doc["sequence"] == sequence, "unexpected event")
            blocks = [self.rpc(i, "block", height=height) for i in self.proc]
            hashes = {b["block_id"]["hash"] for b in blocks}
            require(len(hashes) == 1 and all(b["block"]["header"]["chain_id"] == self.name
                    for b in blocks), "block disagreement")
            return doc, app, height, hashes.pop()

        doc, app, height, block = self.wait(sample, timeout, stage)
        for i in self.proc:
            vals = self.rpc(i, "validators", height=height)["validators"]
            require(len(vals) == 4 and {v["address"]: v["pub_key"] for v in vals} == self.validators
                    and all(int(v["voting_power"]) == 1 for v in vals), "voting power")
        self.note(stage, active=[i+1 for i in self.proc], peers=len(self.proc)-1,
                  height=height, block=block, app=app, seq=sequence)
        return doc, app, height

    def indexed(self, i, raw):
        result = self.rpc(i, "tx", hash="0x"+sha(raw))
        if result is None:
            return None
        require(result["hash"].lower() == sha(raw) and b64decode(result["tx"]) == raw
                and int(result["tx_result"].get("code", 0)) == 0, "indexed transaction mismatch")
        return int(result["height"])

    def canonical_commit(self, i, h, app, raw):
        # Wait for H+1 before using canonical precommits for H and H's post-state.
        result = self.rpc(i, "commit", height=h)
        signed = result["signed_header"]
        commit = signed["commit"]
        block = self.rpc(i, "block", height=h)
        successor = self.rpc(i, "block", height=h+1)["block"]["header"]
        require(result["canonical"] and int(commit["height"]) == h
                and block["block_id"] == commit["block_id"] == successor["last_block_id"]
                and signed["header"] == block["block"]["header"]
                and signed["header"]["chain_id"] == successor["chain_id"] == self.name
                and successor["app_hash"].lower() == app
                and [b64decode(v) for v in block["block"]["data"]["txs"]] == [raw],
                "canonical commit or next-header mismatch")
        votes = [s["validator_address"] for s in commit["signatures"]
                 if int(s["block_id_flag"]) == 2 and s["signature"]]
        require(3 <= len(votes) == len(set(votes)) and set(votes) <= self.validators.keys(),
                "quorum")
        return commit["block_id"]["hash"], sorted(list(self.validators).index(v)+1 for v in votes)

    def history(self, doc, raws):
        require(len(raws) == len(doc["events"]), "history length")
        records = []
        for n, raw in enumerate(raws):
            tx = decode(raw)
            h = doc["events"][n]["height"]
            event = dict(tx=tx, digest=digest(tx), height=h, tx_hash=sha(raw))
            require(event == doc["events"][n] and tx["sequence"] == n+1
                    and tx["payload"]["model_version"] == n, "committed history")
            app = sha(domain("CLP/STATE/1", dict(doc, events=doc["events"][:n+1], sequence=n+1)))
            comparisons = []
            for i in self.proc:
                require(self.indexed(i, raw) == h, "transaction height")
                comparisons.append(self.canonical_commit(i, h, app, raw))
            require(all(x == comparisons[0] for x in comparisons), "commit disagreement")
            records.append(comparisons[0])
        return records

    def save_and_send(self, raw):
        with (self.root / ("intent-%d.cj1" % decode(raw)["sequence"])).open("xb") as out:
            out.write(raw)
            out.flush()
            os.fsync(out.fileno())
        start = clock()
        ack = self.rpc(0, "broadcast_tx_sync", tx="0x"+raw.hex())
        require(isinstance(ack, dict) and ack["code"] == 0 and ack["hash"].lower() == sha(raw),
                "expected admission")
        return start

    def confirm(self, stage, raws, start):
        raw = raws[-1]
        tx = decode(raw)
        h = self.wait(lambda: self.indexed(0, raw), 50, "transaction indexing")
        elapsed = round(clock()-start, 3)
        doc, app, tip = self.agree(stage, len(raws), h+1)
        block, votes = self.history(doc, raws)[-1]
        require(set(votes) <= {i+1 for i in self.proc}, "unexpected unavailable voter")
        p = tx["payload"]
        self.note("committed", seq=len(raws), height=h, tip=tip, app=app, block=block, voters=votes,
                  seconds_to_index=elapsed, event=tx["event_id"], kind=tx["event_type"],
                  digest=digest(tx), tx_hash=sha(raw), model=p["model_hash"],
                  manifest=p.get("manifest_hash"), root=p.get("merkle_root"))
        return doc, app, tip

    def reject(self, txs, raws, expected):
        results = []
        for why, raw in negatives(txs, self.key, raws[1]):
            ack = self.rpc(0, "broadcast_tx_sync", tx="0x"+raw.hex())
            if isinstance(ack, str):
                require((why, ack) in (("replay", "cache"), ("oversize", "oversize")), "stage")
                results.append(ack)
            else:
                reason = "duplicate" if why == "replay" else why
                require(ack["code"] != 0 and ack["log"] == reason, "unexpected rejection " + why)
                results.append("CheckTx-" + reason)
            require(self.wait(lambda: self.read(0), 4, "negative read")[0] == expected, "mutation")
        doc, _, _ = self.agree("negative agreement", 2)
        require(doc == expected, "unexpected evidence after rejection")
        self.history(doc, raws[:2])
        self.note("negative cases", results=results)

    def run(self, txs):
        raws = [sign(self.key, tx) for tx in txs]
        for i in range(4):
            self.start(i)
        self.agree("A baseline", 0)
        self.confirm("A initialization", raws[:1], self.save_and_send(raws[0]))
        healthy, _, h = self.confirm("A round 1", raws[:2], self.save_and_send(raws[1]))
        self.reject(txs, raws, healthy)

        self.stop(3)
        fourth = self.signing_state(3)
        self.agree("B three online", 2, h)
        three, app, tip = self.confirm("B round 2", raws[:3], self.save_and_send(raws[2]))
        require(self.signing_state(3) == fourth, "offline signing drift")

        self.stop(2)
        third = self.signing_state(2)
        self.agree("C two online", 3, tip)
        time.sleep(5)  # drain pre-existing votes before establishing a new baseline
        before, _, floor = self.agree("C settled", 3, tip)
        require(before == three, "pre-outage state")
        pending = self.save_and_send(raws[3])
        samples = 0
        while clock()-pending < 15:
            for i in self.proc:
                require(self.read(i) == (before, app, floor) and self.indexed(i, raws[3]) is None
                        and int(self.rpc(i, "status")["sync_info"]["latest_block_height"]) == floor,
                        "unexpected progress without quorum")
            samples += 1
            time.sleep(.5)
        self.note("C pending", height=floor, app=app, samples=samples,
                  seconds=round(clock()-pending, 3), tx_hash=sha(raws[3]),
                  mempool=[self.rpc(i, "num_unconfirmed_txs")["n_txs"] for i in self.proc])

        require(self.signing_state(2) == third, "third signing drift")
        recovery = clock()
        self.start(2)
        # No automatic replay. Reconcile the existing event against the durable intent.
        outcome = self.wait(lambda: self.read(0), 5, "inspect pending")
        require(outcome[0]["sequence"] in (3, 4), "recovery sequence")
        self.note("D reconcile", sequence=outcome[0]["sequence"],
                  indexed=self.indexed(0, raws[3]), rebroadcast=False)
        recovered, _, h = self.confirm("D round 3", raws[:4], recovery)

        require(self.signing_state(3) == fourth, "fourth signing drift")
        self.start(3)
        state, _, final = self.agree("E caught up", 4, h)
        require(state == recovered, "catch-up")
        self.history(state, raws[:4])
        self.stop(0, 1, 2, 3)
        pins = [self.signing_state(i) for i in range(4)]
        self.note("full stop", ports_closed=all(closed(p) for p in self.ports),
                  logical_bytes=logical(self.root))
        for i in range(4):
            require(self.signing_state(i) == pins[i], "signing state drift")
            self.start(i)
        after, _, _ = self.agree("full restart", 4, final+1)
        require(after == state, "restart evidence")
        self.history(after, raws[:4])
        self.confirm("post-restart round 4", raws, self.save_and_send(raws[4]))
        self.check_listeners()


if __name__ == "__main__":
    name = sys.argv[1]
    txs = experiment(name)
    lab = Experiment(name)
    try:
        lab.run(txs)
    finally:
        lab.finish()
