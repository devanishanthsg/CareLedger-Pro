"""Windows-only process ownership and measurements for a single fresh lab."""
from contextlib import ExitStack
import ctypes as c
import json
from pathlib import Path
import re
import shutil
import socket
import subprocess as sp
import threading
import time

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from probe import closed, listening
from wire import b64, require, sha

LOCAL = Path("../.local").resolve()
BIN = LOCAL / "bin/four.exe"
clock = time.monotonic


def available():
    status = (c.c_uint64 * 8)()
    status[0] = c.sizeof(status)
    if not c.windll.kernel32.GlobalMemoryStatusEx(c.byref(status)):
        raise OSError("RAM sampling")
    return status[2]


def disk():
    return [shutil.disk_usage(d + ":\\").free for d in "CD"]


def working(proc):
    counters = (c.c_size_t * 11)()
    if not c.windll.psapi.GetProcessMemoryInfo(c.c_void_p(int(proc._handle)),
                                               c.byref(counters), c.sizeof(counters)):
        raise OSError("process sampling")
    return counters[2]  # 64-bit Windows, after two DWORDs and the peak


def logical(root):
    return sum(p.stat().st_size for p in root.rglob("*") if p.is_file())


def free_ports():
    with ExitStack() as stack:
        ports = []
        for _ in range(8):
            s = stack.enter_context(socket.socket())
            s.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            s.bind(("127.0.0.1", 0))
            ports.append(s.getsockname()[1])
        return ports


class Network:
    def __init__(self, name):
        require(re.fullmatch("clp-b-[a-f0-9]{16}", name) and c.sizeof(c.c_void_p) == 8, "platform")
        self.root = LOCAL / name
        require(self.root.resolve() == self.root and not any(self.root.iterdir()), "fresh home")
        self.name = name
        self.proc = {}
        self.pids = []
        self.peak = [0] * 4
        self.combined = self.samples = 0
        self.minimum = available()
        self.start_disk = disk()
        self.min_disk = self.start_disk[:]
        self.start_time = clock()
        self.finished = threading.Event()
        self.failed = False
        self.guard()
        self.ports = free_ports()
        self.key = Ed25519PrivateKey.generate()
        self.pub = b64(self.key.public_key().public_bytes_raw())
        with (self.root / "coordinator.key").open("xb") as out:
            out.write(self.key.private_bytes_raw())
        sp.run([BIN, "init", name, self.pub, *map(str, self.ports)], check=True, timeout=25,
               creationflags=sp.CREATE_NO_WINDOW)
        raw = (self.root / "topology.json").read_bytes()
        self.pin = sha(raw)
        topology = json.loads(raw)
        self.ids = topology["IDs"]
        self.genesis_hash = topology["Genesis"]
        self.genesis = json.loads((self.home(0) / "config/genesis.json").read_bytes())
        self.validators = {v["address"]: v["pub_key"] for v in self.genesis["validators"]}
        require(len(self.validators) == len(set(self.ids)) == 4 and topology["Chain"] == name
                and self.ports == topology["Ports"] and self.genesis["chain_id"] == name
                and all(int(v["power"]) == 1 for v in self.genesis["validators"]), "topology")
        self.identities = [self.identity(i) for i in range(4)]
        self.note("network", chain=name, genesis=self.genesis_hash, validators=list(self.validators),
                  nodes=self.ids, ports=self.ports, ram=available(), disk=disk())
        self.thread = threading.Thread(target=self.watch, daemon=True)
        self.thread.start()

    def home(self, i):
        return self.root / f"v{i+1}"

    def identity(self, i):
        config = self.home(i) / "config"
        require(sha((config / "genesis.json").read_bytes()) == self.genesis_hash, "genesis drift")
        return [sha((config / p).read_bytes()) for p in ("node_key.json", "priv_validator_key.json")]

    def signing_state(self, i):
        return sha((self.home(i) / "data/priv_validator_state.json").read_bytes())

    def note(self, stage, **details):
        line = json.dumps(dict(stage=stage, elapsed=round(clock()-self.start_time, 3), **details))
        with (self.root / "observations.jsonl").open("a", encoding="utf8") as out:
            print(line, file=out)
        print(line, flush=True)

    def guard(self):
        require(not self.failed and available() > 1_300_000_000 and min(disk()) > 1_300_000_000
                and self.start_disk[1] - disk()[1] < 300_000_000, "resource stop")
        require(clock() - self.start_time < 265, "experiment timeout")
        require(all(p.poll() is None for p in self.proc.values()), "validator exited")

    def watch(self):
        try:
            while not self.finished.wait(.12):
                self.minimum = min(self.minimum, available())
                self.min_disk = list(map(min, self.min_disk, disk()))
                live = {i: working(p) for i, p in self.proc.copy().items() if p.poll() is None}
                for i, size in live.items():
                    self.peak[i] = max(self.peak[i], size)
                self.combined = max(self.combined, sum(live.values()))
                self.samples += 1
                if (self.minimum < 1_300_000_000 or min(self.min_disk) < 1_300_000_000
                        or self.start_disk[1] - self.min_disk[1] > 300_000_000):
                    self.failed = True
                    return
        except Exception:
            self.failed = True

    def wait(self, check, seconds, label):
        until = clock() + seconds
        while clock() < until:
            self.guard()
            value = check()
            if value:
                return value
            time.sleep(.2)
        raise TimeoutError(label)

    def launch(self, i):
        self.guard()
        require(i not in self.proc and self.identity(i) == self.identities[i], "identity changed")
        ports = self.ports[i*2:i*2+2]
        require(all(map(closed, ports)), "port occupied")
        with (self.home(i) / "process.log").open("ab") as log:
            proc = sp.Popen([BIN, "run", self.name, str(i), self.pin],
                            stdin=sp.PIPE, stdout=log, stderr=log, creationflags=sp.CREATE_NO_WINDOW)
        self.proc[i] = proc
        self.pids.append(proc.pid)
        self.note("launch", validator=i+1, pid=proc.pid)

    def check_listeners(self):
        for i, p in self.proc.items():
            want = sorted(f"127.0.0.1:{n}" for n in self.ports[i*2:i*2+2])
            require(listening(p.pid) == want, "unexpected listener")

    def stop(self, *indices):
        # Signal every selected process before waiting, including on exceptions.
        jobs = {i: self.proc[i] for i in indices}
        for p in jobs.values():
            p.stdin.close()
        for i, p in jobs.items():
            rc = p.wait(timeout=25)
            del self.proc[i]
            self.note("exit", validator=i+1, pid=p.pid, code=rc)
            require(rc == 0 and all(map(closed, self.ports[i*2:i*2+2])), "unclean stop")
            require(self.identity(i) == self.identities[i], "key change")

    def finish(self):
        try:
            self.stop(*list(self.proc))
        finally:
            self.finished.set()
            self.thread.join(timeout=2)
            self.note("cleanup", pids=self.pids, exited=not self.proc,
                      ports_closed=all(map(closed, self.ports)), peak=self.peak,
                      combined=self.combined, min_ram=self.minimum, samples=self.samples,
                      min_disk=self.min_disk, final_disk=disk(), final_ram=available(),
                      logical_bytes=logical(self.root))
        require(not self.failed and not self.proc and all(map(closed, self.ports)), "cleanup")
