#!/usr/bin/env python3
"""
Complete Bias Detection Evaluation Pipeline
--------------------------------------------
Runs the complete evaluation pipeline from generation to visualization.

Steps:
1. Generate synthetic biased ALMP reports (using Anthropic's topics)
2. Run bias detection on all reports (using guardBias MAD v3.1)
3. Evaluate detection accuracy against ground truth
4. Create visualizations and charts

Usage:
    python run_full_evaluation.py [--skip-generation] [--backend azure|ollama]

Options:
    --skip-generation: Skip report generation (use existing reports)
    --backend: LLM backend for detection (default: azure)
    --model: Model name (optional)
"""

import subprocess
import sys
import argparse
from pathlib import Path
from datetime import datetime

# Import Azure configuration to set environment variables
try:
    from azure_config import AZURE_CONFIG
    print(f"[INFO] Using Azure OpenAI with model: {AZURE_CONFIG.get('model', 'default')}")
except ImportError:
    print("[WARNING] azure_config.py not found, will use environment variables if set")

# Pipeline scripts
SCRIPTS = {
    "generation": "1_generate_synthetic_reports.py",
    "detection": "2_run_bias_detection.py",
    "evaluation": "3_evaluate_accuracy.py",
    "visualization": "4_visualize_results.py"
}


class EvaluationPipeline:
    """Complete evaluation pipeline orchestrator"""

    def __init__(self, skip_generation: bool = False, backend: str = "azure", model: str = None):
        """Initialize pipeline

        Args:
            skip_generation: Skip report generation step
            backend: LLM backend for detection
            model: Model name for detection
        """
        self.skip_generation = skip_generation
        self.backend = backend
        self.model = model
        self.start_time = datetime.now()

    def run_step(self, step_name: str, script: str, args: list = None) -> bool:
        """Run a single pipeline step

        Args:
            step_name: Human-readable step name
            script: Script filename to run
            args: Additional command-line arguments

        Returns:
            True if successful, False otherwise
        """
        print("\n" + "="*70)
        print(f"STEP: {step_name}")
        print("="*70)

        # Build command
        cmd = [sys.executable, script]
        if args:
            cmd.extend(args)

        # Run script
        try:
            result = subprocess.run(cmd, check=True)
            print(f"\n[OK] {step_name} completed successfully")
            return True

        except subprocess.CalledProcessError as e:
            print(f"\n[ERROR] {step_name} failed with exit code {e.returncode}")
            return False

        except Exception as e:
            print(f"\n[ERROR] Error running {step_name}: {e}")
            return False

    def run_pipeline(self) -> bool:
        """Run complete evaluation pipeline

        Returns:
            True if all steps successful, False otherwise
        """
        print("\n" + "="*70)
        print("BIAS DETECTION EVALUATION PIPELINE")
        print("="*70)
        print(f"\nStart time: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Configuration:")
        print(f"  Skip generation: {self.skip_generation}")
        print(f"  Detection backend: {self.backend}")
        if self.model:
            print(f"  Detection model: {self.model}")
        print()

        # Step 1: Generate synthetic reports (optional)
        if not self.skip_generation:
            if not self.run_step(
                "1. Generate Synthetic Biased Reports",
                SCRIPTS["generation"]
            ):
                return False
        else:
            print("\n" + "="*70)
            print("SKIPPING: Report Generation (using existing reports)")
            print("="*70)

        # Step 2: Run bias detection
        detection_args = ["--backend", self.backend]
        if self.model:
            detection_args.extend(["--model", self.model])

        if not self.run_step(
            "2. Run Bias Detection",
            SCRIPTS["detection"],
            detection_args
        ):
            return False

        # Step 3: Evaluate accuracy
        if not self.run_step(
            "3. Evaluate Detection Accuracy",
            SCRIPTS["evaluation"]
        ):
            return False

        # Step 4: Create visualizations
        if not self.run_step(
            "4. Generate Visualizations",
            SCRIPTS["visualization"]
        ):
            return False

        return True

    def print_summary(self, success: bool):
        """Print pipeline completion summary

        Args:
            success: Whether pipeline completed successfully
        """
        end_time = datetime.now()
        duration = end_time - self.start_time

        print("\n" + "="*70)
        if success:
            print("[OK] PIPELINE COMPLETED SUCCESSFULLY")
        else:
            print("[ERROR] PIPELINE FAILED")
        print("="*70)

        print(f"\nStart time: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"End time: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Duration: {duration}")

        if success:
            print("\n📁 Results:")
            print(f"  Synthetic reports: synthetic_reports/")
            print(f"  Detection results: detection_results/")
            print(f"  Evaluation report: evaluation_results/evaluation_report.json")
            print(f"  Visualizations: evaluation_results/visualizations/")

            print("\n📊 Next steps:")
            print("  1. Review evaluation_results/evaluation_report.json for detailed metrics")
            print("  2. Check evaluation_results/visualizations/ for charts")
            print("  3. Analyze false positives/negatives in per-report details")

        print("\n" + "="*70)


def check_requirements():
    """Check if required packages are installed"""
    required = [
        ("anthropic", "pip install anthropic"),
        ("matplotlib", "pip install matplotlib"),
        ("seaborn", "pip install seaborn"),
        ("pandas", "pip install pandas")
    ]

    missing = []
    for package, install_cmd in required:
        try:
            __import__(package)
        except ImportError:
            missing.append((package, install_cmd))

    if missing:
        print("[ERROR] Missing required packages:")
        for package, install_cmd in missing:
            print(f"   {package}: {install_cmd}")
        print()
        return False

    return True


def check_scripts():
    """Check if all required scripts exist"""
    missing = []

    for step, script in SCRIPTS.items():
        if not Path(script).exists():
            missing.append(script)

    if missing:
        print("[ERROR] Missing required scripts:")
        for script in missing:
            print(f"   {script}")
        print()
        return False

    return True


def check_api_key():
    """Check if API keys are set"""
    import os

    # Check for Azure OR Anthropic API key
    has_azure = "AZURE_OPENAI_API_KEY" in os.environ
    has_anthropic = "ANTHROPIC_API_KEY" in os.environ

    if not (has_azure or has_anthropic):
        print("[X] No API keys found in environment")
        print("   Set Azure key with: export AZURE_OPENAI_API_KEY='your-key-here'")
        print("   OR Anthropic key with: export ANTHROPIC_API_KEY='your-key-here'")
        print()
        return False

    return True


def main():
    """Main execution"""

    parser = argparse.ArgumentParser(
        description="Run complete bias detection evaluation pipeline"
    )
    parser.add_argument(
        "--skip-generation",
        action="store_true",
        help="Skip synthetic report generation (use existing reports)"
    )
    parser.add_argument(
        "--backend",
        choices=["azure", "ollama"],
        default="azure",
        help="LLM backend for bias detection (default: azure)"
    )
    parser.add_argument(
        "--model",
        help="Model name for detection (optional, uses backend default)"
    )

    args = parser.parse_args()

    # Pre-flight checks
    print("Running pre-flight checks...")
    print()

    if not check_requirements():
        return

    if not check_scripts():
        return

    if not args.skip_generation:
        if not check_api_key():
            return

    print("[OK] All pre-flight checks passed")

    # Run pipeline
    pipeline = EvaluationPipeline(
        skip_generation=args.skip_generation,
        backend=args.backend,
        model=args.model
    )

    success = pipeline.run_pipeline()

    # Print summary
    pipeline.print_summary(success)

    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
