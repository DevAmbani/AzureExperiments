#!/usr/bin/env python3
"""
Quick Cloud vs Local Performance Test
Focused on key architectural decision metrics
"""

import asyncio
import time
import statistics
import sys
import os

# Add project root to path
sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))

from src.models.azure_openai_client import AzureOpenAIClient


async def quick_architecture_comparison():
    """Quick test focusing on key architectural decision points"""
    print("🚀 QUICK CLOUD vs LOCAL ARCHITECTURE TEST")
    print("=" * 50)

    client = AzureOpenAIClient()

    # Test 1: Single request latency (most important baseline)
    print("📡 Testing single request latency...")
    latencies = []

    for i in range(10):
        start = time.perf_counter()
        try:
            response = await client.classify_text(
                "Technology companies are investing in AI."
            )
            latency = (time.perf_counter() - start) * 1000  # Convert to ms
            latencies.append(latency)
            print(f"   Request {i+1}: {latency:.1f}ms")
        except Exception as e:
            print(f"   Request {i+1}: ERROR - {e}")

    if latencies:
        avg_latency = statistics.mean(latencies)
        print(f"\n📊 Cloud Average Latency: {avg_latency:.1f}ms")
        print(f"📊 Cloud Min/Max: {min(latencies):.1f}ms / {max(latencies):.1f}ms")

    # Test 2: Burst handling (5 concurrent requests)
    print(f"\n🔄 Testing burst handling (5 concurrent requests)...")
    start_time = time.perf_counter()

    tasks = [client.classify_text(f"Burst test message {i}") for i in range(5)]
    try:
        responses = await asyncio.gather(*tasks, return_exceptions=True)
        burst_time = (time.perf_counter() - start_time) * 1000
        successful = [r for r in responses if not isinstance(r, Exception)]

        print(f"   Total time: {burst_time:.1f}ms")
        print(f"   Success rate: {len(successful)}/5")
        print(f"   Avg time per request: {burst_time/5:.1f}ms")

    except Exception as e:
        print(f"   Burst test error: {e}")

    # Test 3: Rapid sequential requests (rate limiting check)
    print(f"\n⚡ Testing rapid sequential requests...")
    rapid_latencies = []

    for i in range(5):
        start = time.perf_counter()
        try:
            await client.classify_text(f"Rapid message {i}")
            rapid_latency = (time.perf_counter() - start) * 1000
            rapid_latencies.append(rapid_latency)
            print(f"   Rapid {i+1}: {rapid_latency:.1f}ms")
        except Exception as e:
            print(f"   Rapid {i+1}: ERROR - {e}")

    # Summary comparison
    print(f"\n🏆 QUICK COMPARISON SUMMARY")
    print("-" * 40)

    if latencies:
        cloud_avg = statistics.mean(latencies)
        local_estimated = 45  # Typical local GPU inference

        print(f"Azure Cloud Average: {cloud_avg:.1f}ms")
        print(f"Local Estimated:     {local_estimated:.1f}ms")

        if cloud_avg < local_estimated:
            winner = "Cloud"
            advantage = local_estimated - cloud_avg
        else:
            winner = "Local"
            advantage = cloud_avg - local_estimated

        print(f"Winner: {winner} (by {advantage:.1f}ms)")

        # Throughput estimates
        cloud_rps = 1000 / cloud_avg  # requests per second
        local_rps = 1000 / local_estimated

        print(f"\nThroughput estimates:")
        print(f"Cloud: {cloud_rps:.1f} requests/second")
        print(f"Local: {local_rps:.1f} requests/second")

        # Cost estimate
        monthly_requests = 100000  # Example volume
        cloud_cost = monthly_requests * 0.000016  # GPT-4.1-Mini pricing
        local_cost = 380  # Monthly operational cost estimate

        print(f"\nCost estimate (100K requests/month):")
        print(f"Cloud: ${cloud_cost:.2f}/month")
        print(f"Local: ${local_cost:.2f}/month (operational only)")

        print(f"\n🎯 KEY INSIGHTS:")
        print(f"   • Latency winner: {winner}")
        print(f"   • Cloud scales infinitely, local limited by hardware")
        print(f"   • Local requires ${4500} initial investment")
        print(f"   • Cloud has zero maintenance, local needs ongoing care")


if __name__ == "__main__":
    asyncio.run(quick_architecture_comparison())
