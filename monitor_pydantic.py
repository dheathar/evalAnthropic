#!/usr/bin/env python3
"""Monitor Pydantic detection progress"""
import time
from pathlib import Path
import json

print("Monitoring Pydantic-based detection progress...\n")

last_count = 0
while True:
    files = list(Path('detection_results_gpt4o').glob('*_detection.json'))
    count = len(files)

    if count != last_count:
        print(f"[{time.strftime('%H:%M:%S')}] {count}/10 detection files found")

        # Check which are valid
        valid = 0
        for f in files:
            try:
                data = json.loads(f.read_text(encoding='utf-8'))
                if 'detection_summary' in data and 'metadata' in data:
                    valid += 1
            except:
                pass

        print(f"  Valid: {valid}/{count}")
        last_count = count

        if count >= 10:
            print("\n[COMPLETE] All 10 reports processed!")
            break

    time.sleep(10)
