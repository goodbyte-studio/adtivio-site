# Preserve CI entry point; full four-width test now covers the multi-page site.
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).with_name("multipage-smoke.py")),run_name="__main__")
