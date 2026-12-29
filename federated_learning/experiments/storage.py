"""Windows-only trusted operator boundary. No import-time private access."""
from pathlib import Path
import json
import os
import shutil
import subprocess
from time import monotonic, time

from experiments.synthetic_integration import _peak
from ..model_registry import _root, _read, _stage, disk_event
from ..model_artifacts import _canonical
from ..experiment_authorization import require
from .plan import PROJECT, verified_plan, digest

DATA = PROJECT.with_name(PROJECT.name + "-data")
BASE = DATA / "experiments" / "m11"
HOME = BASE / "heart-pilot"
_SEAL = object()

# Require a protected parent ACL and inheritable operator control. No ACL edits.
_ACL = r"""
$ErrorActionPreference='Stop'
$p=Get-Item -LiteralPath $env:M11_CHECK
$a=Get-Acl -LiteralPath $p.FullName
$s=[System.Security.Principal.SecurityIdentifier]
$me=[System.Security.Principal.WindowsIdentity]::GetCurrent().User.Value
if($a.GetOwner($s).Value -ne $me){exit 1}
if($env:M11_PARENT -eq 'yes' -and !$a.AreAccessRulesProtected){exit 1}
$ok=$false
foreach($r in $a.GetAccessRules($true,$true,$s)){
 if($r.IdentityReference.Value -notin @($me,'S-1-5-18') -or $r.AccessControlType -ne 'Allow'){exit 1}
 if($r.IdentityReference.Value -eq $me -and $r.FileSystemRights.HasFlag([System.Security.AccessControl.FileSystemRights]::FullControl)){
  if(!$p.PSIsContainer -or ([int]$r.InheritanceFlags -eq 3 -and [int]$r.PropagationFlags -eq 0)){$ok=$true}
 }
}
if(!$ok){exit 1}
"""


def _acl(path):
    require(os.name == "nt")
    _root(path if path.is_dir() else path.parent)
    info = path.lstat()
    require(not info.st_file_attributes & 1024)
    exe = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    result = subprocess.run([str(exe), "-NonInteractive", "-NoProfile", "-Command", _ACL],
                            env=dict(os.environ, M11_CHECK=str(path),
                                     M11_PARENT="yes" if path == BASE else "no"),
                            capture_output=True, timeout=15)
    require(result.returncode == 0)


def _size(path):
    total = 0
    for entry in os.scandir(path):
        info = entry.stat(follow_symlinks=False)
        require(not entry.is_symlink() and not getattr(info, "st_file_attributes", 0) & 1024)
        total += _size(entry.path) if entry.is_dir() else info.st_size
    return total


def _limits(elapsed, peak, retained, extra, combined, free):
    require(0 <= elapsed < 1800 and 0 < peak < 2**30 and 0 <= extra <= 10000000)
    require(retained + extra <= 2**20 and combined + extra <= 3000000000
            and free >= 2**30 + extra)


def _approval(raw, expected, now):
    doc = json.loads(raw)
    expiry = doc["expires_utc"]
    require(type(expiry) is int and now < expiry <= now + 86400)
    require(raw == _canonical(dict(stage="M11-03-C", operator="Monish", plan=expected,
                                   decision="approved", expires_utc=expiry)))
    return expiry


class Access:
    def __init__(self, seal, plan_id, expiry, start, baseline):
        require(seal is _SEAL)
        self._seal, self.plan_id, self.expiry = seal, plan_id, expiry
        self.start, self.baseline, self.root = start, baseline, HOME
        self.peak_disk = 0
        self.prepared = False
        self.receipt = _canonical(dict(plan=plan_id, consumed=True, expires=expiry))

    def check(self, extra=0):
        require(self._seal is _SEAL and self.root == HOME and time() < self.expiry)
        _root(self.root)
        require(_read(self.root / "consumed") == self.receipt)
        if self.prepared:
            require(digest(_read(self.root / "plan")) == self.plan_id)
        size = _size(self.root)
        self.peak_disk = max(self.peak_disk, size)
        _limits(monotonic()-self.start, _peak(), size, extra, self.baseline + size,
                shutil.disk_usage(self.root).free)

    def save(self, name, data, *, replace=False):
        require(name in {"plan", "ledger", "results", "central"} |
                {f"local-{i}" for i in range(6)})
        self.check(len(data))
        target = self.root / name
        if replace:
            require(name == "ledger")
            _read(target)
        else:
            require(not os.path.lexists(target))
        os.replace(_stage(self.root, data), target)
        disk_event(self.root, "replace" if replace else "install")
        require(_read(target) == data)
        self.check()


def authorize(confirmation=None):
    start = monotonic()
    plan = verified_plan()
    identity = digest(plan)
    require(type(confirmation) is str and confirmation == identity)
    _acl(BASE)
    approval = BASE / "approval.json"
    _acl(approval)
    expiry = _approval(_read(approval), identity, time())
    baseline = _size(PROJECT) + _size(DATA)
    _limits(monotonic()-start, _peak(), 0, 2**20, baseline, shutil.disk_usage(BASE).free)
    HOME.mkdir(exist_ok=False)
    _acl(HOME)
    access = Access(_SEAL, identity, expiry, start, baseline)
    with (HOME / "consumed").open("xb") as out:
        out.write(access.receipt)
        out.flush()
        os.fsync(out.fileno())
    access.save("plan", plan)
    _acl(HOME / "consumed")
    _acl(HOME / "plan")
    return access
