#!/usr/bin/env python3
"""
Standalone Cloud vs Local Architecture Test
No imports from main project - standalone Azure test
"""

import asyncio
import time
import statistics
import os
from openai import AsyncAzureOpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


async def test_azure_performance():
    """Test Azure OpenAI performance directly"""
    print("🚀 AZURE CLOUD PERFORMANCE TEST")
    print("=" * 50)

    # Initialize Azure OpenAI client directly
    client = AsyncAzureOpenAI(
        api_key=os.getenv("AZURE_OPENAI_KEY"),
        api_version="2024-02-01",
        azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    )

    # Test single request latency
    print("📡 Testing Azure cloud latency...")
    latencies = []

    test_message = "Technology companies are investing heavily in artificial intelligence to transform their business operations and improve customer experiences."

    for i in range(10):
        start = time.perf_counter()
        try:
            response = await client.chat.completions.create(
                model="gpt-35-turbo",  # Use your actual deployment name
                messages=[
                    {
                        "role": "system",
                        "content": "Classify this text into one of these categories: Technology, Sports, Business, Entertainment. Respond with just the category name.",
                    },
                    {"role": "user", "content": test_message},
                ],
                max_tokens=10,
                temperature=0,
            )

            latency = (time.perf_counter() - start) * 1000  # Convert to ms
            latencies.append(latency)

            classification = response.choices[0].message.content.strip()
            print(f"   Request {i+1}: {latency:.1f}ms -> {classification}")

        except Exception as e:
            print(f"   Request {i+1}: ERROR - {e}")

    # Calculate statistics
    if latencies:
        avg_latency = statistics.mean(latencies)
        min_latency = min(latencies)
        max_latency = max(latencies)
        std_dev = statistics.stdev(latencies) if len(latencies) > 1 else 0

        print(f"\n📊 AZURE CLOUD RESULTS:")
        print(f"   Average latency: {avg_latency:.1f}ms")
        print(f"   Min/Max latency: {min_latency:.1f}ms / {max_latency:.1f}ms")
        print(f"   Standard deviation: {std_dev:.1f}ms")
        print(f"   Requests per second: {1000/avg_latency:.1f}")

        # Test concurrent requests
        print(f"\n🔄 Testing 5 concurrent requests...")
        start_time = time.perf_counter()

        tasks = []
        for i in range(5):
            task = client.chat.completions.create(
                model="gpt-35-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": "Classify this text: Technology, Sports, Business, or Entertainment. One word only.",
                    },
                    {
                        "role": "user",
                        "content": f"Concurrent test message {i}: AI and machine learning advances.",
                    },
                ],
                max_tokens=5,
                temperature=0,
            )
            tasks.append(task)

        try:
            responses = await asyncio.gather(*tasks, return_exceptions=True)
            concurrent_time = (time.perf_counter() - start_time) * 1000

            successful = [r for r in responses if not isinstance(r, Exception)]
            print(f"   Total time: {concurrent_time:.1f}ms")
            print(f"   Success rate: {len(successful)}/5")
            print(f"   Average per request: {concurrent_time/5:.1f}ms")
            print(f"   Effective throughput: {5000/concurrent_time:.1f} req/sec")

        except Exception as e:
            print(f"   Concurrent test error: {e}")

        # Comparison with typical local setup
        print(f"\n🏆 CLOUD vs LOCAL COMPARISON:")
        print("-" * 40)

        local_latency = 45  # Typical local GPU inference (ms)
        local_rps = 22  # Typical local throughput

        print(f"Azure Cloud:")
        print(f"   • Latency: {avg_latency:.1f}ms")
        print(f"   • Throughput: {1000/avg_latency:.1f} req/sec")
        print(f"   • Scaling: Virtually unlimited")
        print(f"   • Setup: Zero infrastructure")
        print(f"   • Cost: $0.000016 per request")

        print(f"\nLocal GPU (estimated):")
        print(f"   • Latency: {local_latency}ms")
        print(f"   • Throughput: {local_rps} req/sec")
        print(f"   • Scaling: Limited by GPU memory")
        print(f"   • Setup: $4500+ hardware + setup time")
        print(f"   • Cost: $380/month operational")

        # Decision factors
        if avg_latency < local_latency:
            print(
                f"\n✅ Azure Cloud wins on latency ({local_latency - avg_latency:.1f}ms faster)"
            )
        else:
            print(
                f"\n✅ Local setup wins on latency ({avg_latency - local_latency:.1f}ms faster)"
            )

        # Break-even analysis
        monthly_operational = 380  # Local monthly costs
        cost_per_request = 0.000016
        breakeven_requests = monthly_operational / cost_per_request

        print(f"\n💰 Cost break-even: {breakeven_requests:,.0f} requests/month")
        print(f"   • Below {breakeven_requests:,.0f} req/month: Cloud is cheaper")
        print(f"   • Above {breakeven_requests:,.0f} req/month: Local is cheaper")

        print(f"\n🎯 ARCHITECTURAL RECOMMENDATION:")
        print("   Consider these factors:")
        print("   • Request volume (cost break-even)")
        print("   • Latency requirements")
        print("   • Scaling needs (predictable vs dynamic)")
        print("   • Maintenance preference (managed vs self-hosted)")
        print("   • Data privacy requirements")
        print("   • Initial capital availability")

    else:
        print("❌ All requests failed - check Azure configuration")


if __name__ == "__main__":
    # Check environment variables
    if not os.getenv("AZURE_OPENAI_KEY"):
        print("❌ AZURE_OPENAI_KEY environment variable not set")
        exit(1)
    if not os.getenv("AZURE_OPENAI_ENDPOINT"):
        print("❌ AZURE_OPENAI_ENDPOINT environment variable not set")
        exit(1)

    asyncio.run(test_azure_performance())
