#!/usr/bin/env python3
"""
Quick Foundry vs OpenAI Comparison
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parents[2]))


def run_comparison():
    """Run quick comparison between Foundry and OpenAI"""
    print("🏗️  Foundry vs Azure OpenAI Comparison")
    print("=" * 40)

    print("📊 Feature Comparison:")
    print()

    comparison = [
        ("Direct API Access", "✅ Azure OpenAI", "⚠️  Foundry (via pipelines)"),
        ("Model Variety", "✅ GPT-3.5, GPT-4", "✅ Multiple providers"),
        ("Fine-tuning", "✅ Native support", "✅ MLflow integration"),
        ("Cost Control", "✅ Direct pricing", "⚠️  Pipeline overhead"),
        ("Latency", "✅ Low latency", "⚠️  Pipeline latency"),
        ("Scalability", "✅ Auto-scaling", "✅ Kubernetes-based"),
        ("Monitoring", "⚠️  Basic metrics", "✅ Comprehensive MLOps"),
        ("Data Privacy", "✅ Azure security", "✅ Enterprise controls"),
    ]

    for feature, openai, foundry in comparison:
        print(f"🔹 {feature:<15} | {openai:<20} | {foundry}")

    print()
    print("🎯 Recommendations:")
    print("✅ Use Azure OpenAI for:")
    print("   • Direct API applications")
    print("   • Low latency requirements")
    print("   • Simple deployments")
    print()
    print("✅ Use Azure AI Foundry for:")
    print("   • Complex ML pipelines")
    print("   • Multi-model orchestration")
    print("   • Enterprise MLOps")
    print()

    print("💡 Your current setup (Azure OpenAI) is optimal for this use case!")


if __name__ == "__main__":
    run_comparison()
