import ctypes
import hashlib
import importlib.metadata
import json
import os
import platform
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
info={'python':platform.python_version(),'platform':platform.platform(),'cpu_threads':os.cpu_count()}
if os.name=='nt':
    import winreg
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r'HARDWARE\DESCRIPTION\System\CentralProcessor\0') as key:
        info['cpu']=winreg.QueryValueEx(key,'ProcessorNameString')[0].strip()
    class Memory(ctypes.Structure):
        _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(s,ctypes.c_ulonglong) for s in ['total','available','page_total','page_available','virtual_total','virtual_available','extended']]
    mem=Memory();mem.length=ctypes.sizeof(mem);ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
    info['ram_gib']=round(mem.total/1024**3,1)
info['packages']={p:importlib.metadata.version(p) for p in ['streamlit','fastembed','numpy','onnxruntime','python-dotenv','jsonschema','reportlab','pypdf','pytest']}
info['model']='bartowski/Qwen2.5-1.5B-Instruct-GGUF / Q4_K_M'
model=ROOT/'models/Qwen2.5-1.5B-Instruct-Q4_K_M.gguf'
if model.exists():
    with model.open('rb') as f: info['model_sha256']=hashlib.file_digest(f,'sha256').hexdigest()
info['llama_cpp_build']='b13269'
(ROOT/'results').mkdir(exist_ok=True)
(ROOT/'results/environment.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in info.items() if k!='packages'},indent=2))
