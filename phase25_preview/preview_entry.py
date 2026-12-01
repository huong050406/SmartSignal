import sys, runpy
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path[:0]=[str(root),str(root/"scripts")]
runpy.run_path(str(root/"scripts/smart_radar_app.py"),run_name="__main__")
