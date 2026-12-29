"""Independent Windows process-tree guard. No execution on import."""
import ctypes as c
import subprocess as sp
import time
import os
import sys
import _winapi as w
import struct
from ..experiment_authorization import require

k=c.WinDLL("kernel32",use_last_error=True)
H=c.c_void_p
k.CreateJobObjectW.restype=H
k.OpenProcess.restype=H
def ok(x):
    if not x: raise c.WinError(c.get_last_error())
    return x
def _supervise(code, seconds, cap, marker=""):
    require(0 < seconds <= 1800 and 0 < cap <= 2**30 and c.sizeof(H)==8)
    job=H(ok(k.CreateJobObjectW(None,None)))
    b=c.create_string_buffer(144)
    struct.pack_into('I',b,16,0x2000)
    ok(k.SetInformationJobObject(job,9,b,144))
    env=dict(os.environ, M11_JOB=marker, PSModulePath=os.path.join(os.environ["SystemRoot"],"System32","WindowsPowerShell","v1.0","Modules"),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',BLIS_NUM_THREADS='1')
    start=time.monotonic()
    ph,th,_,_=w.CreateProcess(None,sp.list2cmdline([sys.executable,'-B','-c',code]),None,None,False,4,env,None,sp.STARTUPINFO())
    try:
        ok(k.AssignProcessToJobObject(job,H(ph)))
        require(k.ResumeThread(H(th))==1)
    except:
        w.TerminateProcess(ph,1)
        raise
    peak=n=0; reason='exit'
    def query(i):
        buf=c.create_string_buffer(1024)
        ok(k.QueryInformationJobObject(job,i,buf,48 if i==1 else 1024,None))
        return buf.raw
    try:
        while True:
            raw=query(3); count=struct.unpack_from('I',raw,4)[0]
            if not count:break
            n=max(n,count); total=0
            for pid in struct.unpack_from('Q'*count,raw,8):
                h=k.OpenProcess(0x410,False,pid)
                if not h:
                    if c.get_last_error()==87:continue
                    ok(h)
                mem=c.create_string_buffer(80)
                try:
                    ok(c.windll.psapi.GetProcessMemoryInfo(H(h),mem,80))
                    total+=struct.unpack_from('Q',mem,16)[0]
                finally:w.CloseHandle(h)
            peak=max(peak,total)
            if total>=cap or time.monotonic()-start>=seconds:
                reason='memory' if total>=cap else 'timeout'
                ok(k.TerminateJobObject(job,9));break
            time.sleep(.025)
        w.WaitForSingleObject(ph,5000)
        return dict(reason=reason, processes=n, sampled_peak=peak,
                    seconds=time.monotonic()-start, job_cpu=sum(struct.unpack_from('qq',query(1)))/1e7,
                    exit_code=w.GetExitCodeProcess(ph))
    finally:
        w.CloseHandle(int(job.value));w.CloseHandle(th);w.CloseHandle(ph)

def launch(batch=None, confirmation=None):
    from .matrix import verified
    verified(batch, confirmation)
    code = ("from federated_learning.experiments.batch import _run\n"
            "try:\n print(_run(%r, %r), flush=True)\n"
            "except BaseException:\n raise SystemExit(1) from None" % (batch, confirmation))
    return _supervise(code, 1800, 2**30, confirmation)
