#!/usr/bin/env python3
"""
Quick Model Testing - Consolidated from multiple test scripts
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parents[2]))

from src.models.azure_openai_client import AzureOpenAIClient


async def run_quick_test():
    """Run quick test of all deployed models"""
    print("🧪 Quick Model Test")
    print("=" * 30)

    client = AzureOpenAIClient()

    models = [
        ("GPT-3.5-Turbo", "gpt-35-turbo"),
        ("GPT-4o", "gpt-4o"),
        ("GPT-4.1-Mini", "gpt-4.1-mini"),
    ]

    test_text = "Apple announces new iPhone with advanced AI capabilities and improved camera features."

    results = []

    for name, deployment in models:
        try:
            result = await client.single_inference(deployment, test_text)
            print(f"✅ {name}: {result.prediction}")
            print(f"   💰 Cost: ${result.cost_estimate:.6f}")
            print(f"   ⏱️  Latency: {result.latency:.3f}s")
            print(f"   🎯 Tokens: {result.tokens_used}")
            print()

            results.append(
                {
                    "name": name,
                    "cost": result.cost_estimate,
                    "latency": result.latency,
                    "tokens": result.tokens_used,
                    "prediction": result.prediction,
                }
            )

        except Exception as e:
            print(f"❌ {name}: Error - {e}")
            print()

    if results:
        print("🏆 QUICK SUMMARY:")
        print("-" * 30)

        cheapest = min(results, key=lambda x: x["cost"])
        fastest = min(results, key=lambda x: x["latency"])

        print(f"💰 Cheapest: {cheapest['name']} (${cheapest['cost']:.6f})")
        print(f"⚡ Fastest: {fastest['name']} ({fastest['latency']:.3f}s)")

        # Cost comparison
        baseline = next((r for r in results if "3.5" in r["name"]), results[0])
        print(f"\n💡 Cost vs Baseline:")
        for result in results:
            if result != baseline:
                savings = (baseline["cost"] - result["cost"]) / baseline["cost"] * 100
                print(f"   {result['name']}: {savings:+.1f}%")

    return results


def run_quick_test_sync():
    """Synchronous wrapper for run_quick_test"""
    return asyncio.run(run_quick_test())


if __name__ == "__main__":
    asyncio.run(run_quick_test())
