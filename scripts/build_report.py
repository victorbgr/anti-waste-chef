import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).with_name("build_report_adaptive.py")),run_name="__main__")
