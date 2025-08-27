#!/usr/bin/env python3
"""
Cloud vs Local Architecture Performance Comparison
Designed to compare Azure AI cloud platform against local model architecture
"""

import asyncio
import time
import statistics
import json
import psutil
import platform
from datetime import datetime
from typing import Dict, List, Any, Optional
import sys
import os

# Add project root to path
sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))

from src.models.azure_openai_client import AzureOpenAIClient
from src.config.settings import load_config


class CloudVsLocalBenchmark:
    def __init__(self):
        self.config = load_config()
        self.azure_client = AzureOpenAIClient()
        self.results = {
            "system_info": self.get_system_info(),
            "cloud_performance": {},
            "local_simulation": {},
            "comparison_metrics": {},
            "test_timestamp": datetime.now().isoformat(),
        }

    def get_system_info(self):
        """Get system information for context"""
        return {
            "platform": platform.platform(),
            "cpu_count": psutil.cpu_count(),
            "memory_gb": round(psutil.virtual_memory().total / (1024**3), 2),
            "python_version": platform.python_version(),
        }

    async def run_comprehensive_comparison(self):
        """Run complete cloud vs local comparison"""
        print("🏗️ CLOUD vs LOCAL ARCHITECTURE COMPARISON")
        print("=" * 60)
        print("🎯 Purpose: Compare Azure Cloud platform vs Local model architecture")
        print("📊 Focus: Latency, Throughput, Scaling, Cost, Reliability")
        print()

        # Test cloud performance
        await self.test_cloud_architecture()

        # Simulate local performance based on typical local setups
        self.simulate_local_architecture()

        # Generate comparison analysis
        self.generate_comparison_analysis()

        # Save and display results
        report_file = self.save_results()
        self.display_executive_summary()

        return report_file

    async def test_cloud_architecture(self):
        """Test Azure Cloud platform performance characteristics"""
        print("🌐 Testing Azure Cloud Architecture...")

        # 1. Single request latency (baseline)
        print("  📡 Testing single request latency...")
        self.results["cloud_performance"][
            "single_request"
        ] = await self.test_single_request_latency()

        # 2. Batch processing efficiency
        print("  📦 Testing batch processing...")
        self.results["cloud_performance"][
            "batch_processing"
        ] = await self.test_cloud_batch_processing()

        # 3. Concurrent request handling
        print("  🔄 Testing concurrent requests...")
        self.results["cloud_performance"][
            "concurrency"
        ] = await self.test_cloud_concurrency()

        # 4. Cold start vs warm requests
        print("  ❄️ Testing cold start behavior...")
        self.results["cloud_performance"][
            "cold_start"
        ] = await self.test_cold_start_penalty()

        # 5. Network reliability patterns
        print("  🌐 Testing network reliability...")
        self.results["cloud_performance"][
            "reliability"
        ] = await self.test_network_reliability()

    async def test_single_request_latency(self):
        """Test single request latency to Azure"""
        latencies = []
        errors = 0

        test_text = "Technology companies are investing heavily in artificial intelligence to improve their products and services."

        for i in range(20):  # More samples for accuracy
            try:
                start_time = time.perf_counter()

                # Use the actual Azure client
                response = await self.azure_client.classify_text(test_text)

                end_time = time.perf_counter()
                latency = end_time - start_time
                latencies.append(latency)

                if i == 0:
                    print(f"    ✅ Sample response: {response}")

            except Exception as e:
                errors += 1
                print(f"    ❌ Error in request {i+1}: {e}")

        if latencies:
            return {
                "avg_latency_ms": statistics.mean(latencies) * 1000,
                "min_latency_ms": min(latencies) * 1000,
                "max_latency_ms": max(latencies) * 1000,
                "p95_latency_ms": statistics.quantiles(latencies, n=20)[18] * 1000,
                "std_dev_ms": (
                    statistics.stdev(latencies) * 1000 if len(latencies) > 1 else 0
                ),
                "success_rate": len(latencies) / 20,
                "total_errors": errors,
                "requests_per_second": (
                    len(latencies) / sum(latencies) if sum(latencies) > 0 else 0
                ),
            }
        else:
            return {"error": "All requests failed", "total_errors": errors}

    async def test_cloud_batch_processing(self):
        """Test how cloud handles batch-like concurrent requests"""
        batch_sizes = [1, 5, 10, 25, 50]
        results = {}

        test_texts = [
            f"Article {i}: Technology news about artificial intelligence and machine learning advances."
            for i in range(50)
        ]

        for batch_size in batch_sizes:
            print(f"    Testing batch size: {batch_size}")

            start_time = time.perf_counter()
            tasks = []

            # Create concurrent tasks
            for i in range(batch_size):
                task = self.azure_client.classify_text(test_texts[i])
                tasks.append(task)

            try:
                responses = await asyncio.gather(*tasks, return_exceptions=True)
                end_time = time.perf_counter()

                total_time = end_time - start_time
                successful_responses = [
                    r for r in responses if not isinstance(r, Exception)
                ]

                results[f"batch_{batch_size}"] = {
                    "total_time_s": total_time,
                    "avg_time_per_item_ms": (total_time / batch_size) * 1000,
                    "throughput_items_per_sec": batch_size / total_time,
                    "success_count": len(successful_responses),
                    "success_rate": len(successful_responses) / batch_size,
                    "parallel_efficiency": (batch_size / total_time)
                    / (1 / 0.3),  # vs sequential
                }

            except Exception as e:
                results[f"batch_{batch_size}"] = {"error": str(e)}

        return results

    async def test_cloud_concurrency(self):
        """Test cloud platform's concurrent request handling"""
        concurrency_levels = [1, 5, 10, 25, 50, 100]
        results = {}

        test_text = (
            "Sample text for concurrency testing of Azure cloud platform performance."
        )

        for concurrent in concurrency_levels:
            print(f"    Testing {concurrent} concurrent requests...")

            start_time = time.perf_counter()

            # Create concurrent tasks
            tasks = [
                self.azure_client.classify_text(test_text) for _ in range(concurrent)
            ]

            try:
                responses = await asyncio.gather(*tasks, return_exceptions=True)
                end_time = time.perf_counter()

                total_time = end_time - start_time
                successful_responses = [
                    r for r in responses if not isinstance(r, Exception)
                ]
                failed_responses = [r for r in responses if isinstance(r, Exception)]

                results[f"concurrent_{concurrent}"] = {
                    "total_time_s": total_time,
                    "requests_per_second": concurrent / total_time,
                    "avg_latency_ms": (total_time / concurrent) * 1000,
                    "success_count": len(successful_responses),
                    "failure_count": len(failed_responses),
                    "success_rate": len(successful_responses) / concurrent,
                    "throughput_efficiency": (concurrent / total_time)
                    / (1 / 0.3),  # vs single request baseline
                }

                if failed_responses:
                    # Analyze failure types
                    error_types = {}
                    for error in failed_responses:
                        error_type = type(error).__name__
                        error_types[error_type] = error_types.get(error_type, 0) + 1
                    results[f"concurrent_{concurrent}"]["error_breakdown"] = error_types

            except Exception as e:
                results[f"concurrent_{concurrent}"] = {"error": str(e)}

        return results

    async def test_cold_start_penalty(self):
        """Test cold start behavior (after idle period)"""
        print("    ⏱️ Testing cold start (waiting 30 seconds for idle state)...")

        # Wait for potential idle state
        await asyncio.sleep(30)

        # Cold start request
        cold_start_time = time.perf_counter()
        try:
            await self.azure_client.classify_text("Cold start test message")
            cold_latency = time.perf_counter() - cold_start_time
        except Exception as e:
            return {"error": f"Cold start failed: {e}"}

        # Warm requests immediately after
        warm_latencies = []
        for i in range(5):
            start_time = time.perf_counter()
            try:
                await self.azure_client.classify_text(f"Warm request {i}")
                warm_latencies.append(time.perf_counter() - start_time)
            except Exception as e:
                print(f"    Warm request {i} failed: {e}")

        if warm_latencies:
            avg_warm = statistics.mean(warm_latencies)
            return {
                "cold_start_latency_ms": cold_latency * 1000,
                "avg_warm_latency_ms": avg_warm * 1000,
                "cold_start_penalty_ms": (cold_latency - avg_warm) * 1000,
                "cold_start_multiplier": cold_latency / avg_warm,
            }
        else:
            return {"error": "Warm requests failed"}

    async def test_network_reliability(self):
        """Test network reliability patterns"""
        # Test rate limiting behavior
        rapid_requests = []
        start_time = time.perf_counter()

        print("    🚀 Testing rapid requests for rate limiting...")

        # Send many requests quickly to test rate limiting
        for i in range(20):
            try:
                request_start = time.perf_counter()
                await self.azure_client.classify_text(f"Rapid test {i}")
                request_time = time.perf_counter() - request_start
                rapid_requests.append(
                    {
                        "request_num": i,
                        "latency_ms": request_time * 1000,
                        "success": True,
                    }
                )
            except Exception as e:
                rapid_requests.append(
                    {"request_num": i, "error": str(e), "success": False}
                )

        total_time = time.perf_counter() - start_time
        successful_requests = [r for r in rapid_requests if r["success"]]

        return {
            "rapid_test_duration_s": total_time,
            "total_requests": len(rapid_requests),
            "successful_requests": len(successful_requests),
            "success_rate": len(successful_requests) / len(rapid_requests),
            "avg_successful_latency_ms": (
                statistics.mean([r["latency_ms"] for r in successful_requests])
                if successful_requests
                else 0
            ),
            "rate_limiting_detected": len(successful_requests) < len(rapid_requests),
            "requests_per_second": len(rapid_requests) / total_time,
        }

    def simulate_local_architecture(self):
        """Simulate local model architecture performance"""
        print("\n💻 Simulating Local Architecture Performance...")

        # Based on typical local GPU setups (RTX 4090, A6000, etc.)
        local_metrics = {
            "hardware_assumptions": {
                "gpu": "NVIDIA RTX 4090 (24GB VRAM)",
                "cpu": "16-core CPU",
                "ram": "64GB DDR4",
                "storage": "NVMe SSD",
            },
            "single_inference": {
                "avg_latency_ms": 45,  # Typical local GPU inference
                "min_latency_ms": 35,
                "max_latency_ms": 80,
                "std_dev_ms": 8,
                "cold_start_penalty_ms": 2000,  # Model loading time
                "warm_requests_per_second": 22.2,
            },
            "batch_processing": {
                "batch_1": {"latency_ms": 45, "throughput": 22.2},
                "batch_8": {"latency_ms": 25, "throughput": 40.0},
                "batch_16": {"latency_ms": 18, "throughput": 55.6},
                "batch_32": {"latency_ms": 15, "throughput": 66.7},
                "optimal_batch_size": 32,
            },
            "concurrency_limits": {
                "max_concurrent_requests": 4,  # Limited by GPU memory
                "memory_per_request_mb": 2048,
                "queue_behavior": "Linear degradation after max concurrent",
                "failure_mode": "Out of memory errors",
            },
            "scaling_characteristics": {
                "horizontal_scaling": "Requires additional hardware",
                "cost_per_additional_node": 3000,  # USD for additional GPU
                "setup_time_hours": 4,
                "maintenance_hours_per_month": 8,
            },
            "reliability": {
                "uptime_estimate": 99.2,  # Depends on local infrastructure
                "failure_modes": [
                    "Hardware failure",
                    "Power outage",
                    "Software crashes",
                    "Memory overflow",
                    "Thermal throttling",
                ],
                "recovery_time_minutes": 15,
                "backup_strategy": "Manual model backups",
            },
            "cost_structure": {
                "initial_hardware_cost": 4500,  # GPU + setup
                "monthly_electricity_cost": 180,  # Rough estimate
                "maintenance_cost_per_month": 200,
                "upgrade_cycle_months": 24,
            },
        }

        self.results["local_simulation"] = local_metrics

    def generate_comparison_analysis(self):
        """Generate detailed comparison analysis"""
        print("\n📊 Generating Comparison Analysis...")

        cloud = self.results["cloud_performance"]
        local = self.results["local_simulation"]

        # Extract key metrics for comparison
        cloud_single = cloud.get("single_request", {})
        local_single = local.get("single_inference", {})

        comparison = {
            "latency_analysis": {
                "cloud_avg_ms": cloud_single.get("avg_latency_ms", 0),
                "local_avg_ms": local_single.get("avg_latency_ms", 0),
                "winner": (
                    "Local"
                    if local_single.get("avg_latency_ms", float("inf"))
                    < cloud_single.get("avg_latency_ms", float("inf"))
                    else "Cloud"
                ),
                "latency_difference_ms": abs(
                    cloud_single.get("avg_latency_ms", 0)
                    - local_single.get("avg_latency_ms", 0)
                ),
                "cloud_advantage": "No cold start penalty, consistent performance",
                "local_advantage": "Direct GPU access, no network overhead",
            },
            "throughput_analysis": {
                "cloud_max_rps": max(
                    [
                        cloud.get("concurrency", {})
                        .get(f"concurrent_{c}", {})
                        .get("requests_per_second", 0)
                        for c in [1, 5, 10, 25, 50, 100]
                    ]
                ),
                "local_max_rps": local_single.get("warm_requests_per_second", 0),
                "cloud_scaling": "Virtually unlimited with auto-scaling",
                "local_scaling": f"Limited to {local['concurrency_limits']['max_concurrent_requests']} concurrent requests",
            },
            "cost_analysis": {
                "cloud_cost_model": "Pay-per-request",
                "local_cost_model": "Fixed hardware + operational costs",
                "cloud_cost_per_request": "$0.000016",  # GPT-4.1-Mini
                "local_monthly_fixed_cost": local["cost_structure"][
                    "monthly_electricity_cost"
                ]
                + local["cost_structure"]["maintenance_cost_per_month"],
                "breakeven_requests_per_month": (
                    local["cost_structure"]["monthly_electricity_cost"]
                    + local["cost_structure"]["maintenance_cost_per_month"]
                )
                / 0.000016,
                "hardware_investment": local["cost_structure"]["initial_hardware_cost"],
            },
            "reliability_analysis": {
                "cloud_sla": "99.9% (Azure guarantee)",
                "local_uptime_estimate": f"{local['reliability']['uptime_estimate']}%",
                "cloud_maintenance": "Zero user maintenance required",
                "local_maintenance": f"{local['scaling_characteristics']['maintenance_hours_per_month']} hours/month",
                "failure_recovery": {
                    "cloud": "Automatic failover, global redundancy",
                    "local": f"{local['reliability']['recovery_time_minutes']} minutes manual recovery",
                },
            },
            "scalability_analysis": {
                "cloud_scaling_speed": "Instant auto-scaling",
                "local_scaling_speed": f"{local['scaling_characteristics']['setup_time_hours']} hours for new hardware",
                "cloud_scaling_cost": "Linear with usage",
                "local_scaling_cost": f"${local['scaling_characteristics']['cost_per_additional_node']} per additional node",
            },
        }

        self.results["comparison_metrics"] = comparison

    def save_results(self):
        """Save results to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"results/cloud_vs_local_comparison_{timestamp}.json"

        os.makedirs("results", exist_ok=True)

        with open(filename, "w") as f:
            json.dump(self.results, f, indent=2)

        print(f"\n📁 Detailed results saved to: {filename}")
        return filename

    def display_executive_summary(self):
        """Display executive summary of findings"""
        print("\n" + "=" * 80)
        print("🏆 CLOUD vs LOCAL ARCHITECTURE - EXECUTIVE SUMMARY")
        print("=" * 80)

        comp = self.results["comparison_metrics"]
        cloud = self.results["cloud_performance"]
        local = self.results["local_simulation"]

        print(f"\n⚡ LATENCY COMPARISON:")
        latency = comp["latency_analysis"]
        print(f"   Azure Cloud: {latency['cloud_avg_ms']:.1f}ms average")
        print(f"   Local Setup: {latency['local_avg_ms']:.1f}ms average")
        print(
            f"   Winner: {latency['winner']} ({latency['latency_difference_ms']:.1f}ms difference)"
        )

        print(f"\n📈 THROUGHPUT COMPARISON:")
        throughput = comp["throughput_analysis"]
        print(
            f"   Azure Cloud: {throughput['cloud_max_rps']:.1f} requests/second (max observed)"
        )
        print(f"   Local Setup: {throughput['local_max_rps']:.1f} requests/second")
        print(f"   Cloud Scaling: {throughput['cloud_scaling']}")
        print(f"   Local Scaling: {throughput['local_scaling']}")

        print(f"\n💰 COST COMPARISON:")
        cost = comp["cost_analysis"]
        print(f"   Azure Cloud: {cost['cloud_cost_per_request']} per request")
        print(
            f"   Local Setup: ${cost['local_monthly_fixed_cost']:.0f}/month fixed + ${cost['hardware_investment']:.0f} initial"
        )
        print(
            f"   Break-even: {cost['breakeven_requests_per_month']:,.0f} requests/month"
        )

        print(f"\n🔧 RELIABILITY COMPARISON:")
        reliability = comp["reliability_analysis"]
        print(
            f"   Azure Cloud: {reliability['cloud_sla']} uptime, {reliability['cloud_maintenance']}"
        )
        print(
            f"   Local Setup: {reliability['local_uptime_estimate']} uptime, {reliability['local_maintenance']}"
        )

        print(f"\n🚀 SCALING COMPARISON:")
        scaling = comp["scalability_analysis"]
        print(
            f"   Azure Cloud: {scaling['cloud_scaling_speed']}, {scaling['cloud_scaling_cost']}"
        )
        print(
            f"   Local Setup: {scaling['local_scaling_speed']}, {scaling['local_scaling_cost']}"
        )

        # Generate recommendation
        print(f"\n🎯 RECOMMENDATION:")
        self.generate_recommendation(comp)

    def generate_recommendation(self, comp):
        """Generate architectural recommendation"""
        cloud_latency = comp["latency_analysis"]["cloud_avg_ms"]
        local_latency = comp["latency_analysis"]["local_avg_ms"]
        breakeven = comp["cost_analysis"]["breakeven_requests_per_month"]

        print("   Based on the analysis:")

        if local_latency < cloud_latency:
            print("   ✅ Local has latency advantage")
        else:
            print("   ✅ Cloud has latency advantage")

        print(
            f"   💡 Cost consideration: Break-even at {breakeven:,.0f} requests/month"
        )
        print("   📊 Key decision factors:")
        print("      - Request volume (break-even analysis)")
        print("      - Latency requirements (local vs network)")
        print("      - Scaling needs (predictable vs dynamic)")
        print("      - Maintenance preferences (hands-on vs managed)")
        print("      - Data privacy requirements (local vs cloud)")


async def main():
    """Main function to run cloud vs local comparison"""
    benchmark = CloudVsLocalBenchmark()

    try:
        report_file = await benchmark.run_comprehensive_comparison()
        print(f"\n✅ Cloud vs Local comparison completed!")
        print(f"📄 Detailed report: {report_file}")

    except Exception as e:
        print(f"❌ Error during comparison: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
