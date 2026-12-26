"""Bounded Windows harness. Run from blockchain/ using the existing project venv."""
import base64
import ctypes
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from contextlib import contextmanager
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from wire import CHAIN, SIGNER, b64, cj, decode, digest, domain, require, sha, sign, transaction

HOME = Path("../.local/chain").resolve()
NODE = HOME.parent / "bin/careledger-node.exe"
KEY = HOME / "coordinator.key"
PENDING = HOME / "pending.cj1"
HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
clock = time.monotonic


def report(**values):
    print(json.dumps(values, sort_keys=True), flush=True)


def ports():
    with socket.socket() as a, socket.socket() as b:
        a.bind(("127.0.0.1", 0))
        b.bind(("127.0.0.1", 0))
        return [a.getsockname()[1], b.getsockname()[1]]


def init():
    require(HOME.is_dir() and not any(HOME.iterdir()), "use scripts/init-dev.ps1 once")
    key = Ed25519PrivateKey.generate()
    with KEY.open("xb") as f:
        f.write(key.private_bytes_raw())
    (HOME / "coordinator.pub").write_bytes(b64(key.public_key().public_bytes_raw()).encode())
    subprocess.run([NODE, "init", *map(str, ports())], check=True, timeout=25)
    report(initialized=True)


def rpc(port, method, **query):
    url = f"http://127.0.0.1:{port}/{method}?" + urllib.parse.urlencode(query)
    try:
        with HTTP.open(url, timeout=4) as r:
            response = json.loads(r.read(2_000_000))
    except urllib.error.HTTPError as exc:
        response = json.loads(exc.read(8192))
    if "error" in response:
        if "already exists in cache" in str(response["error"]):
            return {"cached": True}
        if method == "tx" and "not found" in str(response["error"]):
            return None
        raise RuntimeError("RPC failure " + method + " " + str(response["error"]["code"]))
    return response["result"]


def wait(get, seconds=15):
    until = clock() + seconds
    while clock() < until:
        value = get()
        if value:
            return value
        time.sleep(.18)
    raise TimeoutError("condition not observed")


def memory(proc):
    # Read only this child process. PROCESS_MEMORY_COUNTERS starts with two DWORDs.
    class Counters(ctypes.Structure):
        _fields_ = [("cb", ctypes.c_uint32), ("faults", ctypes.c_uint32),
                    ("peak", ctypes.c_size_t), ("current", ctypes.c_size_t),
                    ("rest", ctypes.c_size_t * 6)]
    data = Counters()
    handle = ctypes.c_void_p(int(proc._handle))
    if ctypes.windll.psapi.GetProcessMemoryInfo(handle, ctypes.byref(data), ctypes.sizeof(data)):
        report(working_set=data.current, peak_working_set=data.peak)
    times = [ctypes.c_uint64() for _ in range(4)]
    if ctypes.windll.kernel32.GetProcessTimes(handle, *map(ctypes.byref, times)):
        report(cpu_seconds=(times[2].value + times[3].value)/1e7)


def listening(pid):
    lines = subprocess.check_output(["netstat.exe", "-ano", "-p", "tcp"], timeout=8).splitlines()
    return sorted(line.split()[1].decode() for line in lines if len(line.split()) == 5
                  and line.split()[-1] == str(pid).encode() and line.split()[3] == b"LISTENING")


def closed(port):
    with socket.socket() as s:
        s.settimeout(.5)
        return s.connect_ex(("127.0.0.1", port)) != 0


@contextmanager
def node(key):
    chosen = ports()
    port = chosen[0]
    with (HOME / "node.log").open("ab") as log:
        before = clock()
        proc = subprocess.Popen([NODE, "run", *map(str, chosen)], stdin=subprocess.PIPE,
                                stdout=log, stderr=log, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            def ready():
                require(proc.poll() is None, "node exited, inspect restricted log")
                try:
                    rpc(port, "health")
                    info = rpc(port, "status")
                except (OSError, urllib.error.URLError):
                    return None
                return info if int(info["sync_info"]["latest_block_height"]) >= 1 else None
            status = wait(ready, 30)
            elapsed = clock() - before
            listeners = listening(proc.pid)
            require(listeners == sorted(f"127.0.0.1:{p}" for p in chosen), "listener mismatch")
            genesis = rpc(port, "genesis")["genesis"]
            require(genesis["chain_id"] == status["node_info"]["network"] == CHAIN, "chain")
            require(genesis["app_state"] == dict(signer_id=SIGNER,
                    public_key=b64(key.public_key().public_bytes_raw())), "genesis signer")
            validators = rpc(port, "validators")
            require(len(genesis["validators"]) == int(validators["total"]) == 1, "validator count")
            require(genesis["validators"][0]["pub_key"] == validators["validators"][0]["pub_key"],
                    "validator identity")
            require(int(rpc(port, "net_info")["n_peers"]) == 0, "unexpected peer")
            report(startup_seconds=round(elapsed, 3), listeners=listeners, chain=CHAIN,
                   validators=1, rpc_version=status["node_info"]["version"], peers=0)
            yield port
        finally:
            if proc.poll() is None:
                memory(proc)
                proc.stdin.close()  # EOF requests Node.Stop and Wait.
            rc = proc.wait(timeout=25)
            require(rc == 0 and all(map(closed, chosen)), "shutdown failed")
            report(exit_code=rc, closed=chosen)


def read(port):
    answer = rpc(port, "abci_query", path='"/state"')["response"]
    require(int(answer.get("code", 0)) == 0, "query")
    doc = json.loads(base64.b64decode(answer["value"]))
    app = sha(domain("CLP/STATE/1", doc))
    info = rpc(port, "abci_info")["response"]
    require(info["data"] == CHAIN and doc["chain_id"] == CHAIN, "app chain")
    require(base64.b64decode(info["last_block_app_hash"]).hex() == app, "app hash")
    require(doc["sequence"] == len(doc["events"]), "cursor")
    return doc, app, int(info["last_block_height"])


def evidence(port, raw):
    tx = decode(raw)
    expected = sha(raw)
    result = wait(lambda: rpc(port, "tx", hash="0x" + expected))
    height = int(result["height"])
    require(result["hash"].lower() == expected and base64.b64decode(result["tx"]) == raw,
            "transaction identity")
    require(height > 0 and int(result["tx_result"].get("code", 0)) == 0, "execution")
    state, app, tip = read(port)
    matches = [r for r in state["events"] if r["tx"]["event_id"] == tx["event_id"]]
    require(matches == [dict(tx=tx, digest=digest(tx), height=height, tx_hash=expected)],
            "committed event or model mismatch")
    require(tip >= height and state["sequence"] >= tx["sequence"], "progression")
    return state, dict(mode="TRUSTED_LOCAL_RPC", height=height, tx_hash=expected, app_hash=app,
                       event_id=tx["event_id"], digest=digest(tx), sequence=tx["sequence"],
                       model_hash=tx["payload"]["model_hash"], execution=0)


def send(port, key, n):
    before = read(port)[0]
    require(before["sequence"] == n and not PENDING.exists(), "unresolved or unexpected sequence")
    tx = transaction(n)
    if n:
        prev = before["events"][-1]["tx"]["payload"]
        require(prev["model_hash"] == tx["payload"]["base_model_hash"] and
                prev.get("result_model_id", prev.get("initial_model_id")) ==
                tx["payload"]["base_model_id"], "base model")
    raw = sign(key, tx)
    with PENDING.open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    start = clock()
    ack = rpc(port, "broadcast_tx_sync", tx="0x"+raw.hex())
    require(ack.get("code") == 0 and ack["hash"].lower() == sha(raw), "CheckTx")
    state, record = evidence(port, raw)
    require(state["sequence"] == n + 1 and state["events"][:-1] == before["events"], "append")
    report(**record, seconds=round(clock()-start, 3))
    PENDING.unlink()
    return raw


def reject(port, key, replay):
    before, app, _ = read(port)
    for reason in ("signature", "chain", "replay", "duplicate", "base", "participants", "sequence"):
        tx = transaction(2)
        if reason == "chain":
            tx["chain_id"] = "other"
        elif reason == "duplicate":
            tx = transaction(1)
            tx["sequence"] = 3
        elif reason == "base":
            tx["payload"]["base_model_hash"] = sha(b"incorrect base")
        elif reason == "participants":
            tx["payload"]["submission_count"] = 2
        elif reason == "sequence":
            tx["sequence"] = 4
        raw = sign(key, tx)
        if reason == "signature":
            raw = cj(dict(decode(raw), signature=b64(bytes(64))))
        if reason == "replay":
            raw = replay
        ack = rpc(port, "broadcast_tx_sync", tx="0x"+raw.hex())
        if ack.get("cached"):
            require(reason == "replay", "unexpected cache")
            stage = "mempool cache"
        else:
            require(ack["code"] != 0 and ack["log"] == ("duplicate" if reason == "replay" else reason),
                    "unexpected rejection " + reason)
            stage = "CheckTx"
        require(read(port)[:2] == (before, app), "rejection changed state")
        report(rejected=reason, stage=stage, sequence=before["sequence"])


def checkpoint(name):
    free = [shutil.disk_usage(d+":\\").free for d in "CD"]
    require(min(free) >= 1_000_000_000, "reserve")
    report(checkpoint=name, free_bytes=free,
           home_bytes=sum(p.stat().st_size for p in HOME.rglob("*") if p.is_file()))


def main(action):
    if action == "init":
        return init()
    key = Ed25519PrivateKey.from_private_bytes(KEY.read_bytes())
    with node(key) as port:
        initial, app, height = read(port)
        report(initial_height=height, initial_hash=app, sequence=initial["sequence"])
        if action == "inspect":
            for ev in initial["events"]:
                report(**evidence(port, cj(ev["tx"]))[1])
            if PENDING.exists():
                evidence(port, PENDING.read_bytes())
                PENDING.unlink()  # only after matching indexed and committed facts
            return
        require(action == "experiment" and initial["events"] == [], "requires new disposable home")
        zero = send(port, key, 0)
        one = send(port, key, 1)
        reject(port, key, one)
        snapshot, app, height = read(port)
        report(before_restart=height, app_hash=app)
        checkpoint("live")
    with node(key) as port:
        reloaded, recovered, current = read(port)
        require(current >= height and recovered == app and reloaded == snapshot, "restart")
        report(recovered_height=current, app_hash=recovered, sequence=reloaded["sequence"])
        for raw in (zero, one):
            evidence(port, raw)
        send(port, key, 2)
        final = read(port)[0]
        require(len({e["tx"]["event_id"] for e in final["events"]}) == final["sequence"] == 3,
                "duplicate outcome")
        checkpoint("restart")


if __name__ == "__main__":
    main(sys.argv[1])
