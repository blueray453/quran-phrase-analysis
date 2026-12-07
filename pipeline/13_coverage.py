#!/usr/bin/env python3
"""Stage 13: coverage rankings, curves, quality tables and study plan."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).resolve().parents[1] / 'modules/coverage_planner/coverage_planner.py'), run_name='__main__')
