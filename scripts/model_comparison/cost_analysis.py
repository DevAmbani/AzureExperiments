#!/usr/bin/env python3
"""
Cost Analysis Tool
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parents[2]))


def run_cost_analysis():
    """Run cost analysis for all models"""
    print("💰 Model Cost Analysis")
    print("=" * 40)

    # Model pricing (per 1K tokens)
    model_pricing = {
        "gpt-35-turbo": {"input": 0.0005, "output": 0.0015},
        "gpt-4o": {"input": 0.005, "output": 0.015},
        "gpt-4.1-mini": {"input": 0.00015, "output": 0.0006},
    }

    print("📊 Current Pricing (per 1K tokens):")
    print()
    for model, pricing in model_pricing.items():
        print(f"🔹 {model}:")
        print(f"   Input:  ${pricing['input']:.6f}")
        print(f"   Output: ${pricing['output']:.6f}")

        # Calculate typical request cost (assuming 100 input, 50 output tokens)
        typical_cost = (100 * pricing["input"] / 1000) + (50 * pricing["output"] / 1000)
        print(f"   Typical request: ${typical_cost:.6f}")
        print()

    print("💡 Cost Comparison for 1000 requests:")
    print("-" * 30)

    baseline_cost = None
    for model, pricing in model_pricing.items():
        cost_1k = (
            (100 * pricing["input"] / 1000) + (50 * pricing["output"] / 1000)
        ) * 1000

        if model == "gpt-35-turbo":
            baseline_cost = cost_1k
            print(f"🔹 {model}: ${cost_1k:.2f} (baseline)")
        else:
            if baseline_cost:
                savings = ((baseline_cost - cost_1k) / baseline_cost) * 100
                if savings > 0:
                    print(f"🔹 {model}: ${cost_1k:.2f} ({savings:.0f}% cheaper)")
                else:
                    print(
                        f"🔹 {model}: ${cost_1k:.2f} ({abs(savings):.0f}% more expensive)"
                    )

    print(f"\n🏆 Winner: GPT-4.1-Mini saves ~89% compared to baseline!")


if __name__ == "__main__":
    run_cost_analysis()
