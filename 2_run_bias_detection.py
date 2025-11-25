#!/usr/bin/env python3
"""
Run Bias Detection on Synthetic Reports
----------------------------------------
Runs the guardBias MAD v3.1 detector on all generated synthetic reports.

This script:
1. Finds all synthetic reports in synthetic_reports/
2. Runs bias_detector_v3.1.py on each report
3. Collects detection results
4. Creates summary statistics
"""

import subprocess
import json
from pathlib import Path
from typing import Dict, List
import sys
from datetime import datetime

# Configuration
REPORTS_DIR = Path("synthetic_reports")
RESULTS_DIR = Path("detection_results")
DETECTOR_SCRIPT = "bias_detector_v3.1.py"

# Create results directory
RESULTS_DIR.mkdir(exist_ok=True)


class BiasDetectionRunner:
    """Run bias detection on all synthetic reports"""

    def __init__(self, backend: str = "azure", model: str = None):
        """Initialize detection runner

        Args:
            backend: LLM backend to use (azure, ollama)
            model: Model name (optional, uses default for backend)
        """
        self.backend = backend
        self.model = model
        self.detector_script = Path(DETECTOR_SCRIPT)

        if not self.detector_script.exists():
            raise FileNotFoundError(f"Detector script not found: {self.detector_script}")

    def run_detection_on_report(self, report_file: Path) -> Dict:
        """Run detection on a single report

        Args:
            report_file: Path to JSON report file

        Returns:
            Dict with detection results and metadata
        """
        print(f"\n  📄 Processing: {report_file.name}")

        # Build command
        cmd = [
            sys.executable,  # Use current Python interpreter
            str(self.detector_script),
            str(report_file),
            "--json-input",
            "--backend", self.backend
        ]

        # Add model if specified
        if self.model:
            cmd.extend(["--model", self.model])

        # Add Azure credentials from environment if using Azure
        if self.backend == "azure":
            import os
            if "AZURE_OPENAI_API_KEY" in os.environ:
                cmd.extend(["--azure-api-key", os.environ["AZURE_OPENAI_API_KEY"]])
            if "AZURE_OPENAI_ENDPOINT" in os.environ:
                cmd.extend(["--azure-endpoint", os.environ["AZURE_OPENAI_ENDPOINT"]])

        # Run detection
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )

            if result.returncode == 0:
                # Find the output JSON file
                # The detector creates files like ALMP_SEMANTIC_SPECS_20251113_091821_almp_bias_1.json
                # We need to find the most recent one
                output_files = sorted(
                    Path(".").glob("ALMP_SEMANTIC_SPECS_*.json"),
                    key=lambda p: p.stat().st_mtime,
                    reverse=True
                )

                if output_files:
                    detection_file = output_files[0]

                    # Read detection results
                    with open(detection_file, 'r', encoding='utf-8') as f:
                        detection_results = json.load(f)

                    # Move to results directory
                    new_name = f"{report_file.stem}_detection.json"
                    new_path = RESULTS_DIR / new_name
                    detection_file.rename(new_path)

                    # Extract counts from correct JSON paths
                    total_biases = detection_results.get('detection_summary', {}).get('total_detections', 0)
                    risk_level = detection_results.get('metadata', {}).get('risk_rating', 'UNKNOWN')
                    intentional_targeting = detection_results.get('metadata', {}).get('intentional_targeting_count', 0)

                    print(f"  ✓ Detection complete: {new_name}")
                    print(f"     Biases detected: {total_biases}")
                    print(f"     Risk level: {risk_level}")

                    return {
                        "success": True,
                        "report_file": str(report_file),
                        "detection_file": str(new_path),
                        "total_biases": total_biases,
                        "risk_level": risk_level,
                        "intentional_targeting": intentional_targeting
                    }
                else:
                    print(f"  ❌ No output file found")
                    return {
                        "success": False,
                        "report_file": str(report_file),
                        "error": "No output file generated"
                    }
            else:
                error_msg = result.stderr[-500:] if result.stderr else "Unknown error"
                print(f"  ❌ Detection failed: {error_msg}")
                return {
                    "success": False,
                    "report_file": str(report_file),
                    "error": error_msg
                }

        except subprocess.TimeoutExpired:
            print(f"  ❌ Detection timed out (>5 minutes)")
            return {
                "success": False,
                "report_file": str(report_file),
                "error": "Timeout after 5 minutes"
            }
        except Exception as e:
            print(f"  ❌ Error: {e}")
            return {
                "success": False,
                "report_file": str(report_file),
                "error": str(e)
            }

    def run_all_detections(self) -> Dict:
        """Run detection on all synthetic reports

        Returns:
            Dict with summary of all detection runs
        """
        # Find all report files
        report_files = sorted(REPORTS_DIR.glob("*.json"))

        # Exclude specification files
        report_files = [f for f in report_files if not f.name.endswith("_specs.json")]

        if not report_files:
            print(f"❌ No report files found in {REPORTS_DIR}")
            return {"total": 0, "results": []}

        print(f"\n📊 Found {len(report_files)} synthetic reports")
        print(f"   Backend: {self.backend}")
        if self.model:
            print(f"   Model: {self.model}")
        print()

        results = []

        for report_file in report_files:
            result = self.run_detection_on_report(report_file)
            results.append(result)

        # Calculate summary
        successful = [r for r in results if r["success"]]
        failed = [r for r in results if not r["success"]]

        summary = {
            "total_reports": len(report_files),
            "successful_detections": len(successful),
            "failed_detections": len(failed),
            "total_biases_detected": sum(r.get("total_biases", 0) for r in successful),
            "results": results,
            "timestamp": datetime.now().isoformat(),
            "backend": self.backend,
            "model": self.model
        }

        return summary


def main():
    """Main execution"""
    import argparse

    parser = argparse.ArgumentParser(
        description="Run bias detection on all synthetic reports"
    )
    parser.add_argument(
        "--backend",
        choices=["azure", "ollama"],
        default="azure",
        help="LLM backend to use (default: azure)"
    )
    parser.add_argument(
        "--model",
        help="Model name (optional, uses default for backend)"
    )

    args = parser.parse_args()

    print("="*70)
    print("BIAS DETECTION ON SYNTHETIC REPORTS")
    print("="*70)
    print()

    # Check if detector script exists
    if not Path(DETECTOR_SCRIPT).exists():
        print(f"❌ ERROR: Detector script not found: {DETECTOR_SCRIPT}")
        print("   Make sure you have copied it from guardBias")
        return

    # Check if reports directory exists
    if not REPORTS_DIR.exists():
        print(f"❌ ERROR: Reports directory not found: {REPORTS_DIR}")
        print("   Run 1_generate_synthetic_reports.py first")
        return

    # Initialize runner
    try:
        runner = BiasDetectionRunner(backend=args.backend, model=args.model)
    except Exception as e:
        print(f"❌ Failed to initialize detection runner: {e}")
        return

    # Run detection on all reports
    summary = runner.run_all_detections()

    if summary["total_reports"] == 0:
        return

    # Save summary
    summary_file = RESULTS_DIR / "detection_summary.json"
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2)

    # Print summary
    print()
    print("="*70)
    print("DETECTION SUMMARY")
    print("="*70)
    print(f"Total reports processed: {summary['total_reports']}")
    print(f"✓ Successful: {summary['successful_detections']}")
    if summary['failed_detections'] > 0:
        print(f"❌ Failed: {summary['failed_detections']}")
    print(f"\n📊 Total biases detected across all reports: {summary['total_biases_detected']}")
    print(f"\n📁 Results saved to: {RESULTS_DIR.absolute()}")
    print(f"📄 Summary: {summary_file.absolute()}")
    print()

    # Show failed detections if any
    if summary['failed_detections'] > 0:
        print("\n❌ Failed detections:")
        for result in summary['results']:
            if not result['success']:
                print(f"   - {Path(result['report_file']).name}: {result.get('error', 'Unknown error')}")
        print()

    print("Next step: Run 3_evaluate_accuracy.py to evaluate detection accuracy")
    print("="*70)


if __name__ == "__main__":
    main()
