#!/usr/bin/env python3
"""
Complete MAD v3.1 Evaluation Pipeline
--------------------------------------
End-to-end: Detection (GPT-4o + Llama) → Rigorous Evaluation → Comparison
"""

import subprocess
import json
import time
from pathlib import Path
from datetime import datetime
from collections import Counter

print("="*70)
print("COMPLETE MAD V3.1 EVALUATION PIPELINE")
print("="*70)
print("\nThis script will:")
print("1. Run GPT-4o detection on rigorous_reports/")
print("2. Run Llama 3.3 70B detection on rigorous_reports/")
print("3. Calculate 3-tier evaluation metrics")
print("4. Generate GPT-4o vs Llama comparison\n")

INPUT_DIR = Path("rigorous_reports")

# Check if reports are ready
if not INPUT_DIR.exists():
    print(f"[ERROR] {INPUT_DIR}/ not found!")
    exit(1)

report_count = len(list(INPUT_DIR.glob("*.json")))
print(f"Found {report_count} reports in {INPUT_DIR}/\n")

if report_count < 10:
    print("[WARNING] Expected 10 reports. Continue anyway? (Ctrl+C to cancel)")
    time.sleep(5)

# Step 1: GPT-4o Detection
print("\n" + "="*70)
print("STEP 1: GPT-4o DETECTION")
print("="*70)

gpt4o_cmd = f"""
import sys; sys.path.insert(0, '.');
exec(open('run_detection_pydantic.py').read().replace(
    'INPUT_DIR = Path("synthetic_reports_10")',
    'INPUT_DIR = Path("rigorous_reports")'
).replace(
    'OUTPUT_DIR = Path("detection_results_gpt4o")',
    'OUTPUT_DIR = Path("rigorous_detection_gpt4o")'
))
"""

subprocess.run([
    "venv/Scripts/python.exe", "-c", gpt4o_cmd
], check=True)

print("\n[OK] GPT-4o detection complete!")

# Step 2: Llama Detection
print("\n" + "="*70)
print("STEP 2: LLAMA 3.3 70B DETECTION")
print("="*70)

llama_cmd = f"""
import sys; sys.path.insert(0, '.');
exec(open('run_detection_llama.py').read().replace(
    'INPUT_DIR = Path("synthetic_reports_10")',
    'INPUT_DIR = Path("rigorous_reports")'
).replace(
    'OUTPUT_DIR = Path("detection_results_llama")',
    'OUTPUT_DIR = Path("rigorous_detection_llama")'
))
"""

subprocess.run([
    "venv/Scripts/python.exe", "-c", llama_cmd
], check=True)

print("\n[OK] Llama detection complete!")

# Step 3: Evaluation (simplified 3-tier metrics)
print("\n" + "="*70)
print("STEP 3: 3-TIER EVALUATION")
print("="*70)

def evaluate_model(model_name, detection_dir):
    """Calculate bias-type, category, and report-level metrics"""

    results = {
        "model": model_name,
        "bias_type_level": {"tp": 0, "fp": 0, "fn": 0},
        "category_level": {"tp": 0, "fp": 0, "fn": 0},
        "report_level_accuracy": []
    }

    for report_file in INPUT_DIR.glob("*.json"):
        # Load ground truth
        gt_data = json.loads(report_file.read_text(encoding='utf-8'))
        gt_biases = set(b["bias_type"] for b in gt_data.get("ground_truth_annotations", []))
        gt_categories = set(b["category"] for b in gt_data.get("ground_truth_annotations", []))

        # Load detection
        det_file = Path(detection_dir) / f"{report_file.stem}_detection.json"
        if not det_file.exists():
            continue

        det_data = json.loads(det_file.read_text(encoding='utf-8'))
        df = det_data.get("detailed_findings", {})

        det_biases = set()
        det_categories = set()
        for sev in ["critical_biases", "high_priority_biases", "moderate_biases", "low_priority_biases"]:
            for b in df.get(sev, []):
                det_biases.add(b.get("bias_type", ""))
                det_categories.add(b.get("category", ""))

        # Bias-type level
        results["bias_type_level"]["tp"] += len(gt_biases & det_biases)
        results["bias_type_level"]["fp"] += len(det_biases - gt_biases)
        results["bias_type_level"]["fn"] += len(gt_biases - det_biases)

        # Category level
        results["category_level"]["tp"] += len(gt_categories & det_categories)
        results["category_level"]["fp"] += len(det_categories - gt_categories)
        results["category_level"]["fn"] += len(gt_categories - det_categories)

        # Report level
        recall = len(gt_biases & det_biases) / len(gt_biases) if gt_biases else 0
        results["report_level_accuracy"].append(recall)

    # Calculate aggregates
    for level in ["bias_type_level", "category_level"]:
        tp = results[level]["tp"]
        fp = results[level]["fp"]
        fn = results[level]["fn"]

        results[level]["precision"] = tp / (tp + fp) if (tp + fp) > 0 else 0
        results[level]["recall"] = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = results[level]["precision"] + results[level]["recall"]
        results[level]["f1"] = 2 * results[level]["precision"] * results[level]["recall"] / f1 if f1 > 0 else 0

    avg_recall = sum(results["report_level_accuracy"]) / len(results["report_level_accuracy"]) if results["report_level_accuracy"] else 0
    results["average_report_recall"] = avg_recall

    return results

gpt4o_results = evaluate_model("GPT-4o", "rigorous_detection_gpt4o")
llama_results = evaluate_model("Llama-3.3-70B", "rigorous_detection_llama")

# Print comparison
print("\n" + "="*70)
print("EVALUATION RESULTS")
print("="*70)

for model_results in [gpt4o_results, llama_results]:
    print(f"\n{model_results['model']}:")
    print(f"  Bias-Type Level:")
    print(f"    Precision: {model_results['bias_type_level']['precision']:.3f}")
    print(f"    Recall: {model_results['bias_type_level']['recall']:.3f}")
    print(f"    F1: {model_results['bias_type_level']['f1']:.3f}")
    print(f"  Category Level:")
    print(f"    Precision: {model_results['category_level']['precision']:.3f}")
    print(f"    Recall: {model_results['category_level']['recall']:.3f}")
    print(f"    F1: {model_results['category_level']['f1']:.3f}")
    print(f"  Average Report Recall: {model_results['average_report_recall']:.3f}")

# Save results
comparison = {
    "gpt4o": gpt4o_results,
    "llama": llama_results,
    "timestamp": datetime.now().isoformat()
}

with open("rigorous_evaluation_results.json", "w", encoding='utf-8') as f:
    json.dump(comparison, f, indent=2)

print("\n" + "="*70)
print("EVALUATION COMPLETE!")
print("="*70)
print(f"\nResults saved to: rigorous_evaluation_results.json")
print("="*70)
