#!/usr/bin/env python3
"""Monitor detection progress in real-time"""
import time
from pathlib import Path
import json

print("Monitoring detection progress...\n")
print("Press Ctrl+C to stop monitoring\n")

last_count = 0
start_time = time.time()

try:
    while True:
        files = list(Path('detection_results_gpt4o').glob('*_detection.json'))
        successful = sum(1 for f in files if 'detection_summary' in json.loads(f.read_text()))

        if successful != last_count:
            elapsed = time.time() - start_time
            print(f"[{time.strftime('%H:%M:%S')}] {successful}/10 completed ({elapsed/60:.1f} min elapsed)")
            last_count = successful

            if successful == 10:
                print("\n[SUCCESS] All 10 reports completed!")
                break

        time.sleep(30)  # Check every 30 seconds

except KeyboardInterrupt:
    print("\n\nMonitoring stopped.")
    print(f"Final count: {last_count}/10 completed")
