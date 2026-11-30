#!/usr/bin/env python3
"""Run the canonical generator from the AIW source checkout."""
from pathlib import Path
import runpy

if __name__ == "__main__":
    generator = Path(__file__).resolve().parents[1] / "programs/ai-code-tools/generate-ai-index"
    runpy.run_path(str(generator), run_name="__main__")
