#!/usr/bin/env python3
"""
Model Accuracy Comparison
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parents[2]))


def run_accuracy_test():
    """Run detailed accuracy comparison"""
    print("📊 Detailed Model Accuracy Comparison")
    print("=" * 40)
    print(
        "⚠️  This feature uses the comprehensive analysis from your organized scripts."
    )
    print("💡 Running existing comprehensive analysis...")

    try:
        # Import the comprehensive analysis we already have
        from src.experiments.classification_test import run_comprehensive_experiment
        import asyncio

        asyncio.run(run_comprehensive_experiment())
    except Exception as e:
        print(f"❌ Error running accuracy test: {e}")
        print("💡 Try running option 1 (Quick model test) first")


if __name__ == "__main__":
    run_accuracy_test()
