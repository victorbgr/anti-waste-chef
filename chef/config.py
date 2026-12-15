import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / '.env')
DATA = ROOT / 'data'
CACHE = ROOT / '.cache'
CACHE.mkdir(exist_ok=True)

def setting(name, default):
    return os.getenv(name, default)
