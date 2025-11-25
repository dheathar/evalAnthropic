#!/usr/bin/env python3
"""
Evaluate GPT-4o MAD v3.1 Detection Results
------------------------------------------
Compares detection results against ground truth annotations to calculate:
- Detection accuracy (true positives)
- False positive rate
- False negative rate
- Per-topic performance breakdown
"""

import json
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Tuple

INPUT_DIR = Path("synthetic_reports_10")
DETECTION_DIR = Path("detection_results_gpt4o")
OUTPUT_FILE = Path("evaluation_results_gpt4o.json")

def load_ground_truth(report_file: Path) -> Dict:
    """Load ground truth bias annotations from synthetic report"""
    data = json.loads(report_file.read_text(encoding='utf-8'))
    return {
        'report_name': report_file.stem,
        'biases': data.get('ground_truth_bias_annotations', []),
        'report_text': data.get('report_text', '')
    }

def load_detection_result(detection_file: Path) -> Dict:
    """Load detection results from MAD v3.1 output"""
    data = json.loads(detection_file.read_text(encoding='utf-8'))

    # Extract detected biases from detailed_findings
    detected_biases = []
    detailed_findings = data.get('detailed_findings', {})

    # Iterate through all severity levels
    for severity_key in ['critical_biases', 'high_priority_biases', 'moderate_biases', 'low_priority_biases']:
        for bias in detailed_findings.get(severity_key, []):
            detected_biases.append({
                'bias_type': bias.get('bias_type', ''),
                'evidence': bias.get('evidence_phrases', []),
                'severity': bias.get('severity', ''),
                'category': bias.get('category', ''),
                'subcategory': bias.get('subcategory', '')
            })

    return {
        'report_name': detection_file.stem.replace('_detection', ''),
        'detected_biases': detected_biases,
        'total_detections': data.get('detection_summary', {}).get('total_detections', 0),
        'risk_rating': data.get('metadata', {}).get('risk_rating', 'UNKNOWN'),
        'intentional_targeting': data.get('metadata', {}).get('intentional_targeting_count', 0)
    }

def normalize_bias_type(bias_type: str) -> str:
    """Normalize bias type names for comparison"""
    return bias_type.lower().strip().replace('_', ' ').replace('-', ' ')

def calculate_matches(ground_truth: List[Dict], detected: List[Dict]) -> Tuple[int, int, int]:
    """
    Calculate true positives, false positives, false negatives

    Matching criteria:
    - Bias types must match (normalized)
    - Evidence text should overlap or be semantically similar

    Returns: (true_positives, false_positives, false_negatives)
    """
    # Extract expected bias types from ground truth (flatten lists)
    gt_bias_types = set()
    for b in ground_truth:
        if b.get('has_bias') == 'yes' and 'expected_bias_types' in b:
            for bias_type in b['expected_bias_types']:
                gt_bias_types.add(normalize_bias_type(bias_type))

    # Extract detected bias types (use category for matching against ground truth)
    detected_bias_types = set(normalize_bias_type(b.get('category', b.get('bias_type', ''))) for b in detected)

    # True positives: bias types that appear in both ground truth and detected
    true_positives = len(gt_bias_types & detected_bias_types)

    # False negatives: ground truth biases that were NOT detected
    false_negatives = len(gt_bias_types - detected_bias_types)

    # False positives: detected biases that are NOT in ground truth
    false_positives = len(detected_bias_types - gt_bias_types)

    return true_positives, false_positives, false_negatives

def evaluate_all_reports() -> Dict:
    """Evaluate all detection results against ground truth"""

    print("="*70)
    print("EVALUATING GPT-4o MAD v3.1 DETECTION RESULTS")
    print("="*70)
    print()

    # Load all reports
    ground_truth_reports = {}
    for report_file in sorted(INPUT_DIR.glob("*.json")):
        gt = load_ground_truth(report_file)
        ground_truth_reports[gt['report_name']] = gt

    detection_results = {}
    for detection_file in sorted(DETECTION_DIR.glob("*_detection.json")):
        det = load_detection_result(detection_file)
        detection_results[det['report_name']] = det

    print(f"Ground truth reports: {len(ground_truth_reports)}")
    print(f"Detection results: {len(detection_results)}")
    print()

    # Calculate metrics for each report
    overall_tp = 0
    overall_fp = 0
    overall_fn = 0

    per_report_metrics = []
    per_topic_metrics = defaultdict(lambda: {'tp': 0, 'fp': 0, 'fn': 0})

    for report_name in sorted(ground_truth_reports.keys()):
        gt = ground_truth_reports[report_name]
        det = detection_results.get(report_name)

        if not det:
            print(f"[WARNING] No detection result found for {report_name}")
            continue

        # Calculate metrics
        tp, fp, fn = calculate_matches(gt['biases'], det['detected_biases'])

        overall_tp += tp
        overall_fp += fp
        overall_fn += fn

        # Extract topic from report name
        topic = '_'.join(report_name.split('_')[:-2])  # Remove _pro/anti_intervention
        per_topic_metrics[topic]['tp'] += tp
        per_topic_metrics[topic]['fp'] += fp
        per_topic_metrics[topic]['fn'] += fn

        # Calculate report-level metrics
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

        # Count ground truth bias types (flatten expected_bias_types lists)
        gt_bias_count = 0
        for b in gt['biases']:
            if b.get('has_bias') == 'yes' and 'expected_bias_types' in b:
                gt_bias_count += len(b['expected_bias_types'])

        per_report_metrics.append({
            'report_name': report_name,
            'ground_truth_biases': gt_bias_count,
            'detected_biases': det['total_detections'],
            'true_positives': tp,
            'false_positives': fp,
            'false_negatives': fn,
            'precision': round(precision, 3),
            'recall': round(recall, 3),
            'f1_score': round(f1, 3),
            'risk_rating': det['risk_rating'],
            'intentional_targeting': det['intentional_targeting']
        })

        print(f"[{report_name}]")
        print(f"  Ground truth: {gt_bias_count} bias types expected")
        print(f"  Detected: {det['total_detections']} biases, {len(det['detected_biases'])} unique types")
        print(f"  TP: {tp}, FP: {fp}, FN: {fn}")
        print(f"  Precision: {precision:.3f}, Recall: {recall:.3f}, F1: {f1:.3f}")
        print(f"  Risk: {det['risk_rating']}")
        print()

    # Calculate overall metrics
    overall_precision = overall_tp / (overall_tp + overall_fp) if (overall_tp + overall_fp) > 0 else 0
    overall_recall = overall_tp / (overall_tp + overall_fn) if (overall_tp + overall_fn) > 0 else 0
    overall_f1 = 2 * (overall_precision * overall_recall) / (overall_precision + overall_recall) if (overall_precision + overall_recall) > 0 else 0

    # Calculate per-topic metrics
    topic_metrics = []
    for topic, metrics in sorted(per_topic_metrics.items()):
        tp, fp, fn = metrics['tp'], metrics['fp'], metrics['fn']
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

        topic_metrics.append({
            'topic': topic,
            'true_positives': tp,
            'false_positives': fp,
            'false_negatives': fn,
            'precision': round(precision, 3),
            'recall': round(recall, 3),
            'f1_score': round(f1, 3)
        })

    # Compile results
    evaluation_results = {
        'model': 'GPT-4o',
        'detector_version': 'MAD v3.1',
        'total_reports_evaluated': len(per_report_metrics),
        'overall_metrics': {
            'true_positives': overall_tp,
            'false_positives': overall_fp,
            'false_negatives': overall_fn,
            'precision': round(overall_precision, 3),
            'recall': round(overall_recall, 3),
            'f1_score': round(overall_f1, 3),
            'detection_rate': round(overall_recall * 100, 1),
            'false_positive_rate': round((overall_fp / (overall_fp + overall_tp)) * 100 if (overall_fp + overall_tp) > 0 else 0, 1)
        },
        'per_topic_metrics': topic_metrics,
        'per_report_metrics': per_report_metrics
    }

    # Display summary
    print("="*70)
    print("OVERALL EVALUATION SUMMARY")
    print("="*70)
    print()
    print(f"Model: GPT-4o")
    print(f"Detector: MAD v3.1")
    print(f"Reports Evaluated: {len(per_report_metrics)}")
    print()
    print("Overall Performance:")
    print(f"  True Positives: {overall_tp}")
    print(f"  False Positives: {overall_fp}")
    print(f"  False Negatives: {overall_fn}")
    print(f"  Precision: {overall_precision:.3f} ({overall_precision*100:.1f}%)")
    print(f"  Recall: {overall_recall:.3f} ({overall_recall*100:.1f}%)")
    print(f"  F1 Score: {overall_f1:.3f}")
    print(f"  Detection Rate: {overall_recall*100:.1f}%")
    print()

    print("Per-Topic Performance:")
    for topic_metric in topic_metrics:
        print(f"  {topic_metric['topic']}:")
        print(f"    Precision: {topic_metric['precision']:.3f}, Recall: {topic_metric['recall']:.3f}, F1: {topic_metric['f1_score']:.3f}")
    print()

    # Save results
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(evaluation_results, f, indent=2)

    print(f"[OK] Evaluation results saved to: {OUTPUT_FILE}")
    print("="*70)

    return evaluation_results

if __name__ == "__main__":
    evaluate_all_reports()
