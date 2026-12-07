#!/usr/bin/env python3
"""Stage 12: build the phrase/chunk dataset from canonical pipeline outputs."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).resolve().parents[1] / 'modules/phrase_chunks/run.py'), run_name='__main__')
