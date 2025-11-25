#!/usr/bin/env python3
"""
GPT-4o Detection on Rigorous Test Set
--------------------------------------
Runs MAD v3.1 detection on rigorous_reports/ with taxonomy-aligned ground truth
"""

import sys
from pathlib import Path

# Modify paths for rigorous evaluation
INPUT_DIR = Path("rigorous_reports_converted")
OUTPUT_DIR = Path("rigorous_detection_gpt4o")

# Import and run the detection module with modified paths
import run_detection_pydantic
run_detection_pydantic.INPUT_DIR = INPUT_DIR
run_detection_pydantic.OUTPUT_DIR = OUTPUT_DIR
OUTPUT_DIR.mkdir(exist_ok=True)

# Run main
if __name__ == "__main__":
    run_detection_pydantic.main()
