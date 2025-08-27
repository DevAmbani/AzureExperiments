#!/usr/bin/env python3
"""
Fine-Tuning Training Runner
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parents[2]))


def start_training():
    """Start a fine-tuning job"""
    print("🎯 Start Fine-Tuning Job")
    print("=" * 40)

    try:
        from src.models.azure_openai_client import AzureOpenAIClient
        import asyncio
        import os

        # Check available datasets
        data_dir = Path("data/fine_tuning")
        datasets = list(data_dir.glob("ag_news_train_*.jsonl"))

        if not datasets:
            print("❌ No training datasets found!")
            print("💡 Run option 5 (Prepare fine-tuning data) first")
            return

        print("📊 Available datasets:")
        for i, dataset in enumerate(datasets, 1):
            size = dataset.stem.split("_")[-1]
            cost_map = {"1000": "$1.20", "5000": "$6.00", "25000": "$30.00"}
            cost = cost_map.get(size, "Unknown")
            print(f"   {i}. {dataset.name} ({cost})")

        choice = input(f"\nSelect dataset (1-{len(datasets)}): ").strip()

        # For automated testing, avoid interactive input
        if not choice:
            print("\n💡 Interactive mode - would prompt for dataset selection")
            print("🔄 This would proceed to submit fine-tuning job to Azure OpenAI")
            print("⚠️  Requires Azure credentials and will charge your account")
            return

        try:
            selected = datasets[int(choice) - 1]
            print(f"\n🚀 Starting fine-tuning with {selected.name}")
            print(
                "⚠️  Note: This will create a real fine-tuning job and charge your Azure account!"
            )

            confirm = input("Continue? (y/N): ").strip().lower()
            if confirm != "y":
                print("❌ Cancelled")
                return

            # Here you would implement the actual fine-tuning API call
            print("🔄 Fine-tuning job would be submitted...")
            print(
                "💡 Implementation pending - check Azure OpenAI documentation for fine-tuning API"
            )

        except (ValueError, IndexError):
            print("❌ Invalid selection")

    except Exception as e:
        print(f"❌ Error: {e}")


def monitor_training():
    """Monitor fine-tuning progress"""
    print("📊 Monitor Fine-Tuning Progress")
    print("=" * 40)
    print("💡 This would show training progress from Azure OpenAI")
    print("🔄 Feature pending - check Azure portal for training status")


if __name__ == "__main__":
    start_training()
