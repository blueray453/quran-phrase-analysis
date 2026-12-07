#!/usr/bin/env python3
"""Stage 11: build separate QAC, MASAQ and QUL frequency populations."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).resolve().parents[1] / 'modules/reproducible_analysis/run.py'), run_name='__main__')
