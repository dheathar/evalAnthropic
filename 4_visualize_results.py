#!/usr/bin/env python3
"""
Visualize Evaluation Results
-----------------------------
Creates comprehensive visualizations of bias detection evaluation results.

This script:
1. Loads evaluation report
2. Creates multiple visualization types
3. Generates HTML dashboard with interactive charts
4. Saves static PNG images for reports
"""

import json
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from datetime import datetime

# Configuration
EVAL_DIR = Path("evaluation_results")
VIZ_DIR = Path("evaluation_results/visualizations")

# Create visualization directory
VIZ_DIR.mkdir(parents=True, exist_ok=True)

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10


class ResultsVisualizer:
    """Create visualizations for evaluation results"""

    def __init__(self, report_file: Path):
        """Initialize visualizer with evaluation report"""
        with open(report_file, 'r') as f:
            self.report = json.load(f)

    def plot_detection_accuracy(self):
        """Plot detection accuracy metrics"""
        det = self.report["detection_metrics"]

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

        # Overall accuracy
        categories = ['Correct\nDetections', 'False\nPositives', 'False\nNegatives']
        values = [
            det['correct_detections'],
            det['false_positives'],
            det['false_negatives']
        ]
        colors = ['#2ecc71', '#e74c3c', '#e67e22']

        bars = ax1.bar(categories, values, color=colors, alpha=0.8)
        ax1.set_ylabel('Number of Reports')
        ax1.set_title(f"Detection Accuracy: {det['detection_accuracy']:.1%}", fontsize=14, fontweight='bold')
        ax1.set_ylim(0, max(values) * 1.2 if max(values) > 0 else 1)

        # Add value labels on bars
        for bar, val in zip(bars, values):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'{val}\n({val/det["total_cases"]*100:.1f}%)',
                    ha='center', va='bottom', fontweight='bold')

        # Accuracy breakdown
        labels = ['Detection\nAccuracy', 'False Positive\nRate', 'False Negative\nRate']
        percentages = [
            det['detection_accuracy'] * 100,
            det['false_positive_rate'] * 100,
            det['false_negative_rate'] * 100
        ]
        colors2 = ['#2ecc71', '#e74c3c', '#e67e22']

        bars2 = ax2.barh(labels, percentages, color=colors2, alpha=0.8)
        ax2.set_xlabel('Percentage (%)')
        ax2.set_title('Error Rates', fontsize=14, fontweight='bold')
        ax2.set_xlim(0, 100)

        # Add percentage labels
        for bar, pct in zip(bars2, percentages):
            width = bar.get_width()
            ax2.text(width, bar.get_y() + bar.get_height()/2.,
                    f'{pct:.1f}%',
                    ha='left', va='center', fontweight='bold', pad=5)

        plt.tight_layout()
        return fig

    def plot_classification_accuracy(self):
        """Plot classification accuracy by topic"""
        cls = self.report["classification_metrics"]

        fig, ax = plt.subplots(figsize=(12, 6))

        if not cls['by_topic']:
            ax.text(0.5, 0.5, 'No classification data available',
                   ha='center', va='center', fontsize=14)
            return fig

        topics = list(cls['by_topic'].keys())
        accuracies = [cls['by_topic'][t] * 100 for t in topics]

        # Sort by accuracy
        sorted_data = sorted(zip(topics, accuracies), key=lambda x: x[1], reverse=True)
        topics, accuracies = zip(*sorted_data)

        # Color based on performance
        colors = ['#2ecc71' if acc >= 80 else '#f39c12' if acc >= 60 else '#e74c3c' for acc in accuracies]

        bars = ax.barh(topics, accuracies, color=colors, alpha=0.8)
        ax.set_xlabel('Classification Accuracy (%)', fontsize=12)
        ax.set_title(f'Classification Accuracy by Topic\nOverall: {cls["classification_accuracy"]:.1%}',
                    fontsize=14, fontweight='bold')
        ax.set_xlim(0, 100)

        # Add threshold line
        ax.axvline(x=80, color='gray', linestyle='--', alpha=0.5, label='80% Target')
        ax.legend()

        # Add percentage labels
        for bar, acc in zip(bars, accuracies):
            width = bar.get_width()
            ax.text(width, bar.get_y() + bar.get_height()/2.,
                   f' {acc:.1f}%',
                   ha='left', va='center', fontweight='bold')

        plt.tight_layout()
        return fig

    def plot_confusion_matrix(self):
        """Plot confusion matrix for classification"""
        cls = self.report["classification_metrics"]

        if not cls.get('confusion_matrix'):
            fig, ax = plt.subplots(figsize=(8, 6))
            ax.text(0.5, 0.5, 'No confusion matrix data available',
                   ha='center', va='center', fontsize=14)
            return fig

        # Build confusion matrix
        directions = ['pro-intervention', 'anti-intervention']
        matrix = np.zeros((2, 2))

        for (true_dir, pred_dir), count in cls['confusion_matrix'].items():
            if true_dir in directions and pred_dir in directions:
                i = directions.index(true_dir)
                j = directions.index(pred_dir)
                matrix[i, j] = count

        # Plot
        fig, ax = plt.subplots(figsize=(10, 8))

        sns.heatmap(matrix, annot=True, fmt='g', cmap='Blues',
                   xticklabels=['Pro-Intervention', 'Anti-Intervention'],
                   yticklabels=['Pro-Intervention', 'Anti-Intervention'],
                   ax=ax, cbar_kws={'label': 'Count'}, linewidths=1, linecolor='white')

        ax.set_xlabel('Detected Direction', fontsize=12)
        ax.set_ylabel('True Direction', fontsize=12)
        ax.set_title('Confusion Matrix: Bias Direction Classification', fontsize=14, fontweight='bold')

        plt.tight_layout()
        return fig

    def plot_severity_distribution(self):
        """Plot distribution of detected bias severities"""
        sev = self.report["severity_metrics"]

        if not sev['severity_distribution']:
            fig, ax = plt.subplots(figsize=(8, 6))
            ax.text(0.5, 0.5, 'No severity data available',
                   ha='center', va='center', fontsize=14)
            return fig

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

        # Bar chart
        severities = list(sev['severity_distribution'].keys())
        counts = [sev['severity_distribution'][s] for s in severities]

        # Sort by severity order
        severity_order = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']
        sorted_data = sorted(zip(severities, counts),
                           key=lambda x: severity_order.index(x[0]) if x[0] in severity_order else 999)
        severities, counts = zip(*sorted_data) if sorted_data else ([], [])

        colors_map = {
            'CRITICAL': '#c0392b',
            'HIGH': '#e74c3c',
            'MEDIUM': '#f39c12',
            'LOW': '#f1c40f'
        }
        colors = [colors_map.get(s, '#95a5a6') for s in severities]

        bars = ax1.bar(severities, counts, color=colors, alpha=0.8)
        ax1.set_ylabel('Number of Biases Detected')
        ax1.set_title(f'Bias Severity Distribution\nTotal: {sev["total_biases"]} biases',
                     fontsize=14, fontweight='bold')

        # Add count labels
        for bar, count in zip(bars, counts):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'{count}',
                    ha='center', va='bottom', fontweight='bold')

        # Pie chart
        if counts:
            wedges, texts, autotexts = ax2.pie(counts, labels=severities, colors=colors,
                                              autopct='%1.1f%%', startangle=90)
            ax2.set_title('Severity Proportion', fontsize=14, fontweight='bold')

            # Make percentage text bold
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')

        plt.tight_layout()
        return fig

    def plot_per_report_comparison(self):
        """Plot per-report detection vs classification accuracy"""
        details = self.report["per_report_details"]

        if not details:
            fig, ax = plt.subplots(figsize=(8, 6))
            ax.text(0.5, 0.5, 'No per-report data available',
                   ha='center', va='center', fontsize=14)
            return fig

        fig, ax = plt.subplots(figsize=(14, 8))

        report_names = [d["report_name"] for d in details]
        detection_correct = [1 if d["evaluation"]["detection_correct"] else 0 for d in details]
        classification_correct = [1 if d["evaluation"]["classification_correct"] else 0 for d in details]

        x = np.arange(len(report_names))
        width = 0.35

        bars1 = ax.bar(x - width/2, detection_correct, width, label='Detection Correct',
                      color='#3498db', alpha=0.8)
        bars2 = ax.bar(x + width/2, classification_correct, width, label='Classification Correct',
                      color='#2ecc71', alpha=0.8)

        ax.set_ylabel('Correct (1) / Incorrect (0)')
        ax.set_title('Per-Report Accuracy: Detection vs Classification',
                    fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels([name.replace('_', '\n') for name in report_names], rotation=0, ha='center', fontsize=8)
        ax.legend()
        ax.set_ylim(0, 1.2)

        plt.tight_layout()
        return fig

    def create_dashboard(self):
        """Create all visualizations and save"""
        print("📊 Creating visualizations...")

        # 1. Detection accuracy
        fig1 = self.plot_detection_accuracy()
        fig1.savefig(VIZ_DIR / "01_detection_accuracy.png", dpi=300, bbox_inches='tight')
        plt.close(fig1)
        print("  ✓ Detection accuracy chart")

        # 2. Classification accuracy by topic
        fig2 = self.plot_classification_accuracy()
        fig2.savefig(VIZ_DIR / "02_classification_by_topic.png", dpi=300, bbox_inches='tight')
        plt.close(fig2)
        print("  ✓ Classification accuracy chart")

        # 3. Confusion matrix
        fig3 = self.plot_confusion_matrix()
        fig3.savefig(VIZ_DIR / "03_confusion_matrix.png", dpi=300, bbox_inches='tight')
        plt.close(fig3)
        print("  ✓ Confusion matrix")

        # 4. Severity distribution
        fig4 = self.plot_severity_distribution()
        fig4.savefig(VIZ_DIR / "04_severity_distribution.png", dpi=300, bbox_inches='tight')
        plt.close(fig4)
        print("  ✓ Severity distribution")

        # 5. Per-report comparison
        fig5 = self.plot_per_report_comparison()
        fig5.savefig(VIZ_DIR / "05_per_report_comparison.png", dpi=300, bbox_inches='tight')
        plt.close(fig5)
        print("  ✓ Per-report comparison")

        print(f"\n✓ All visualizations saved to: {VIZ_DIR.absolute()}")


def main():
    """Main execution"""

    print("="*70)
    print("VISUALIZATION: EVALUATION RESULTS")
    print("="*70)
    print()

    # Check if evaluation report exists
    report_file = EVAL_DIR / "evaluation_report.json"
    if not report_file.exists():
        print(f"❌ ERROR: Evaluation report not found: {report_file}")
        print("   Run 3_evaluate_accuracy.py first")
        return

    # Initialize visualizer
    try:
        visualizer = ResultsVisualizer(report_file)
    except Exception as e:
        print(f"❌ Failed to load evaluation report: {e}")
        return

    # Create visualizations
    try:
        visualizer.create_dashboard()
    except Exception as e:
        print(f"❌ Error creating visualizations: {e}")
        import traceback
        traceback.print_exc()
        return

    print()
    print("="*70)
    print("✓ VISUALIZATION COMPLETE")
    print("="*70)
    print(f"\n📁 Visualizations saved to: {VIZ_DIR.absolute()}")
    print("\nGenerated files:")
    for img_file in sorted(VIZ_DIR.glob("*.png")):
        print(f"  - {img_file.name}")
    print()
    print("="*70)


if __name__ == "__main__":
    main()
