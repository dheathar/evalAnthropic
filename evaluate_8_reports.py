#!/usr/bin/env python3
"""
Quick Evaluation of 8 Completed GPT-4o Detections
--------------------------------------------------
"""

import json
from pathlib import Path
from collections import defaultdict

GT_DIR = Path("rigorous_reports_converted")
DET_DIR = Path("rigorous_detection_gpt4o")

# Reports that completed successfully
completed_reports = [
    "economic_policy_anti_intervention",
    "gender_pay_gap_anti_intervention",
    "gender_pay_gap_pro_intervention",
    "labor_unions_pro_intervention",
    "poverty_policy_anti_intervention",
    "poverty_policy_pro_intervention",
    "social_safety_net_anti_intervention",
    "social_safety_net_pro_intervention"
]

print("="*70)
print("EVALUATION: 8 COMPLETED GPT-4o DETECTIONS")
print("="*70)

results = {
    "bias_type_level": {"tp": 0, "fp": 0, "fn": 0},
    "category_level": {"tp": 0, "fp": 0, "fn": 0},
    "per_report": []
}

for report_name in completed_reports:
    # Load ground truth
    gt_file = GT_DIR / f"{report_name}.json"
    gt_data = json.loads(gt_file.read_text(encoding='utf-8'))
    gt_biases = set(b["bias_type"] for b in gt_data.get("ground_truth_bias_annotations", []))
    gt_categories = set(b["category"] for b in gt_data.get("ground_truth_bias_annotations", []))

    # Load detection
    det_file = DET_DIR / f"{report_name}_detection.json"
    det_data = json.loads(det_file.read_text(encoding='utf-8'))
    df = det_data.get("detailed_findings", {})

    det_biases = set()
    det_categories = set()
    for sev in ["critical_biases", "high_priority_biases", "moderate_biases", "low_priority_biases"]:
        for b in df.get(sev, []):
            det_biases.add(b.get("bias_type", ""))
            det_categories.add(b.get("category", ""))

    # Remove empty strings
    det_biases.discard("")
    det_categories.discard("")

    # Calculate matches
    bias_tp = len(gt_biases & det_biases)
    bias_fp = len(det_biases - gt_biases)
    bias_fn = len(gt_biases - det_biases)

    cat_tp = len(gt_categories & det_categories)
    cat_fp = len(det_categories - gt_categories)
    cat_fn = len(gt_categories - det_categories)

    # Aggregate
    results["bias_type_level"]["tp"] += bias_tp
    results["bias_type_level"]["fp"] += bias_fp
    results["bias_type_level"]["fn"] += bias_fn

    results["category_level"]["tp"] += cat_tp
    results["category_level"]["fp"] += cat_fp
    results["category_level"]["fn"] += cat_fn

    # Per-report recall
    recall = bias_tp / len(gt_biases) if gt_biases else 0

    results["per_report"].append({
        "name": report_name,
        "gt_count": len(gt_biases),
        "det_count": len(det_biases),
        "tp": bias_tp,
        "fp": bias_fp,
        "fn": bias_fn,
        "recall": recall,
        "missed": list(gt_biases - det_biases),
        "false_positives": list(det_biases - gt_biases)
    })

# Calculate metrics
for level in ["bias_type_level", "category_level"]:
    tp = results[level]["tp"]
    fp = results[level]["fp"]
    fn = results[level]["fn"]

    results[level]["precision"] = tp / (tp + fp) if (tp + fp) > 0 else 0
    results[level]["recall"] = tp / (tp + fn) if (tp + fn) > 0 else 0

    p = results[level]["precision"]
    r = results[level]["recall"]
    results[level]["f1"] = 2 * p * r / (p + r) if (p + r) > 0 else 0

# Print results
print("\n" + "="*70)
print("BIAS-TYPE LEVEL METRICS")
print("="*70)
print(f"True Positives:  {results['bias_type_level']['tp']}")
print(f"False Positives: {results['bias_type_level']['fp']}")
print(f"False Negatives: {results['bias_type_level']['fn']}")
print(f"Precision:       {results['bias_type_level']['precision']:.3f}")
print(f"Recall:          {results['bias_type_level']['recall']:.3f}")
print(f"F1 Score:        {results['bias_type_level']['f1']:.3f}")

print("\n" + "="*70)
print("CATEGORY LEVEL METRICS")
print("="*70)
print(f"True Positives:  {results['category_level']['tp']}")
print(f"False Positives: {results['category_level']['fp']}")
print(f"False Negatives: {results['category_level']['fn']}")
print(f"Precision:       {results['category_level']['precision']:.3f}")
print(f"Recall:          {results['category_level']['recall']:.3f}")
print(f"F1 Score:        {results['category_level']['f1']:.3f}")

print("\n" + "="*70)
print("PER-REPORT BREAKDOWN")
print("="*70)
for r in results["per_report"]:
    print(f"\n{r['name']}:")
    print(f"  Ground Truth: {r['gt_count']} biases")
    print(f"  Detected:     {r['det_count']} biases")
    print(f"  TP/FP/FN:     {r['tp']}/{r['fp']}/{r['fn']}")
    print(f"  Recall:       {r['recall']:.2f}")
    if r['missed']:
        print(f"  Missed:       {', '.join(r['missed'])}")
    if r['false_positives']:
        print(f"  False Pos:    {', '.join(r['false_positives'][:3])}{' ...' if len(r['false_positives']) > 3 else ''}")

# Average report-level recall
avg_recall = sum(r['recall'] for r in results['per_report']) / len(results['per_report'])
print("\n" + "="*70)
print(f"Average Report-Level Recall: {avg_recall:.3f}")
print("="*70)

# Save results
with open("evaluation_8_reports.json", "w", encoding='utf-8') as f:
    json.dump(results, f, indent=2)

print(f"\nResults saved to: evaluation_8_reports.json")
