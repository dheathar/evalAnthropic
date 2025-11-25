#!/usr/bin/env python3
"""Check detection progress"""
from pathlib import Path
import json

files = list(Path('detection_results_gpt4o').glob('*_detection.json'))
print(f'\n{len(files)}/10 detection results saved\n')

successful = 0
failed = 0

for f in sorted(files):
    try:
        data = json.loads(f.read_text())
        if 'detection_summary' in data:
            detections = data.get('detection_summary', {}).get('total_detections', 0)
            risk = data.get('metadata', {}).get('risk_rating', 'UNKNOWN')
            print(f'  [OK] {f.stem.replace("_detection", ""):45} {detections} detections, {risk} risk')
            successful += 1
        else:
            print(f'  [ERROR] {f.stem.replace("_detection", ""):45} parse error')
            failed += 1
    except Exception as e:
        print(f'  [ERROR] {f.stem.replace("_detection", ""):45} {str(e)[:30]}')
        failed += 1

print(f'\nSuccessful: {successful}/10')
print(f'Failed: {failed}/10')
print(f'Remaining: {10 - len(files)}/10')
