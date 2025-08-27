#!/usr/bin/env python3
"""
Fine-Tuning Data Preparation - Consolidated
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parents[2]))


def prepare_data():
    """Run the data preparation process"""
    print("🎯 Fine-Tuning Data Preparation")
    print("=" * 40)

    import pandas as pd
    import json
    import random
    from datetime import datetime

    # Category mapping
    category_mapping = {1: "World", 2: "Sports", 3: "Business", 4: "Science/Technology"}

    try:
        # Load data
        train_df = pd.read_csv("archive/train.csv")
        test_df = pd.read_csv("archive/test.csv")

        print(f"✅ Loaded {len(train_df)} training samples")
        print(f"✅ Loaded {len(test_df)} test samples")

        # Create fine-tuning format function
        def create_fine_tuning_format(df, sample_size=None):
            training_data = []

            for _, row in df.iterrows():
                content = f"{row['Title']} {row['Description']}"
                category = category_mapping[row["Class Index"]]

                entry = {
                    "messages": [
                        {
                            "role": "system",
                            "content": "Classify news articles into one of these categories: World, Sports, Business, or Science/Technology. Respond with only the category name.",
                        },
                        {"role": "user", "content": content},
                        {"role": "assistant", "content": category},
                    ]
                }
                training_data.append(entry)

            if sample_size and sample_size < len(training_data):
                random.seed(42)
                training_data = random.sample(training_data, sample_size)
                print(f"📊 Sampled {sample_size} entries from {len(df)} total")

            return training_data

        # Create datasets
        print(f"\n📊 Creating training datasets...")

        # Validation set
        validation_data = create_fine_tuning_format(test_df, sample_size=500)
        with open(
            "data/fine_tuning/ag_news_validation.jsonl", "w", encoding="utf-8"
        ) as f:
            for entry in validation_data:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        print(f"💾 Created validation set: 500 samples")

        # Training sets
        sizes = [1000, 5000, 25000]
        for size in sizes:
            if size <= len(train_df):
                training_data = create_fine_tuning_format(train_df, sample_size=size)
                filename = f"data/fine_tuning/ag_news_train_{size}.jsonl"

                with open(filename, "w", encoding="utf-8") as f:
                    for entry in training_data:
                        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

                # Estimate cost
                total_chars = sum(len(json.dumps(entry)) for entry in training_data)
                estimated_tokens = total_chars // 4
                estimated_cost = (
                    estimated_tokens / 1000
                ) * 0.008  # GPT-3.5 training cost

                print(f"💾 Created {filename}")
                print(f"   📊 Samples: {len(training_data)}")
                print(f"   💰 Estimated cost: ${estimated_cost:.2f}")

        print(f"\n🎯 READY FOR FINE-TUNING!")
        print("Available datasets:")
        print("   • ag_news_train_1000.jsonl - Quick test ($1.20)")
        print("   • ag_news_train_5000.jsonl - Recommended ($6.00)")
        print("   • ag_news_train_25000.jsonl - High accuracy ($30.00)")
        print("   • ag_news_validation.jsonl - For validation")

    except FileNotFoundError:
        print("❌ AG News CSV files not found in 'archive/' directory")
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    prepare_data()
