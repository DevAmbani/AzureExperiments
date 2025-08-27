#!/usr/bin/env python3
"""
Performance Benchmarking - Comprehensive model testing
"""

import asyncio
import sys
import time
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parents[2]))

from src.data.loader import AGNewsLoader
from src.models.azure_openai_client import AzureOpenAIClient
from src.models.evaluator import ModelEvaluator


async def run_benchmark():
    """Run comprehensive performance benchmark"""
    print("🚀 Performance Benchmark")
    print("=" * 40)

    # Initialize components
    client = AzureOpenAIClient()
    loader = AGNewsLoader()
    evaluator = ModelEvaluator()

    # Load test data
    try:
        test_data = loader.load_test_data()
        print(f"📊 Loaded {len(test_data)} test samples")
    except Exception as e:
        print(f"❌ Error loading test data: {e}")
        return

    # Test sample (adjustable for speed vs accuracy)
    sample_size = 50
    test_sample = test_data[:sample_size]
    texts = [item["text"] for item in test_sample]
    labels = [item["label"] for item in test_sample]

    print(f"🧪 Testing with {sample_size} samples")

    # Models to test
    models = {
        "GPT-3.5-Turbo": "gpt-35-turbo",
        "GPT-4o": "gpt-4o",
        "GPT-4.1-Mini": "gpt-4.1-mini",
    }

    results = []

    for model_name, deployment in models.items():
        print(f"\n🔬 Testing {model_name}...")

        try:
            start_time = time.time()

            # Run inference
            inference_results = await client.batch_inference(deployment, texts)

            end_time = time.time()

            if inference_results:
                # Calculate metrics
                predictions = [r.prediction for r in inference_results]
                accuracy_metrics = evaluator.calculate_accuracy(predictions, labels)

                total_cost = sum(r.cost_estimate for r in inference_results)
                avg_cost = total_cost / len(inference_results)
                avg_latency = sum(r.latency for r in inference_results) / len(
                    inference_results
                )
                throughput = len(inference_results) / (end_time - start_time)

                result = {
                    "model": model_name,
                    "accuracy": accuracy_metrics["accuracy"],
                    "f1_score": accuracy_metrics["f1_score"],
                    "avg_cost": avg_cost,
                    "avg_latency": avg_latency,
                    "throughput": throughput,
                    "total_cost": total_cost,
                    "sample_size": len(inference_results),
                }

                results.append(result)

                print(f"   ✅ Accuracy: {accuracy_metrics['accuracy']:.1%}")
                print(f"   💰 Cost/req: ${avg_cost:.6f}")
                print(f"   ⏱️  Latency: {avg_latency:.3f}s")
                print(f"   🚀 Throughput: {throughput:.1f} req/s")

            else:
                print(f"   ❌ No results returned")

        except Exception as e:
            print(f"   ❌ Error: {e}")

    # Generate summary
    if results:
        print(f"\n🏆 BENCHMARK RESULTS")
        print("=" * 50)

        # Best performers
        best_accuracy = max(results, key=lambda x: x["accuracy"])
        best_cost = min(results, key=lambda x: x["avg_cost"])
        best_speed = min(results, key=lambda x: x["avg_latency"])
        best_throughput = max(results, key=lambda x: x["throughput"])

        print(
            f"🎯 Best Accuracy: {best_accuracy['model']} ({best_accuracy['accuracy']:.1%})"
        )
        print(
            f"💰 Most Cost-Effective: {best_cost['model']} (${best_cost['avg_cost']:.6f})"
        )
        print(
            f"⚡ Fastest Response: {best_speed['model']} ({best_speed['avg_latency']:.3f}s)"
        )
        print(
            f"🚀 Highest Throughput: {best_throughput['model']} ({best_throughput['throughput']:.1f} req/s)"
        )

        # Detailed comparison table
        print(f"\n📊 DETAILED COMPARISON:")
        print("Model           | Accuracy | Cost/req    | Latency | Throughput")
        print("-" * 65)
        for result in results:
            print(
                f"{result['model']:<15} | {result['accuracy']:>7.1%} | ${result['avg_cost']:>9.6f} | {result['avg_latency']:>6.3f}s | {result['throughput']:>8.1f}"
            )

        # Overall recommendation
        print(f"\n💡 RECOMMENDATION:")

        # Calculate overall score (balanced approach)
        for result in results:
            accuracy_score = result["accuracy"] * 100
            cost_score = (1 / result["avg_cost"]) * 100
            speed_score = (1 / result["avg_latency"]) * 10

            overall_score = 0.4 * accuracy_score + 0.3 * cost_score + 0.3 * speed_score
            result["overall_score"] = overall_score

        winner = max(results, key=lambda x: x["overall_score"])
        print(f"   🏆 Overall Winner: {winner['model']}")
        print(f"   📈 Score: {winner['overall_score']:.1f} points")
        print(f"   💡 Best balance of accuracy, cost, and speed")

    return results


def run_benchmark_sync():
    """Synchronous wrapper for run_benchmark"""
    return asyncio.run(run_benchmark())


if __name__ == "__main__":
    asyncio.run(run_benchmark())
