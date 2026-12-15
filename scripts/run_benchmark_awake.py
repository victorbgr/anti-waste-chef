"""Keep Windows awake only while the local benchmark runs; resume on transient failures."""
import ctypes
import os
import subprocess
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if os.name=='nt':ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
try:
    for attempt in range(5):
        code=subprocess.call([sys.executable,'-u','eval.py','--resume'],cwd=ROOT)
        if code==0:break
        print(f'Benchmark interrupted (exit {code}); resume attempt {attempt+2}/5.',flush=True)
    raise SystemExit(code)
finally:
    if os.name=='nt':ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
