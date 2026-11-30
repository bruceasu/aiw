#!/usr/bin/env python3
"""Run the canonical repository indexer from the AIW source checkout."""
from pathlib import Path
import runpy

if __name__ == "__main__":
    indexer = Path(__file__).resolve().parents[1] / "programs/ai-code-tools/ai-code-index"
    runpy.run_path(str(indexer), run_name="__main__")
