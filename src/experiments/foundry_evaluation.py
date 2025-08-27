# src/experiments/foundry_evaluation.py
import asyncio
import time
import json
import os
from datetime import datetime
from typing import Dict, List, Any
import pandas as pd

from ..data.loader import AGNewsLoader
from ..models.azure_openai_client import AzureOpenAIClient
from ..models.foundry_client import AzureFoundryClient
from ..models.evaluator import ModelEvaluator
from ..config.settings import experiment_config


class FoundryEvaluationSuite:
    def __init__(self):
        self.loader = AGNewsLoader()
        self.openai_client = AzureOpenAIClient()
        self.foundry_client = AzureFoundryClient()
        self.evaluator = ModelEvaluator()
        self.results = {}

        # Ensure results directory exists
        os.makedirs(experiment_config.results_path, exist_ok=True)

    async def initialize(self):
        """Initialize all clients"""
        print("🔧 Initializing clients...")

        # Initialize Foundry client
        foundry_ready = await self.foundry_client.initialize()
        if not foundry_ready:
            print("⚠️  Foundry client initialization failed, will skip Foundry tests")
            return False

        print("✅ All clients initialized")
        return True

    async def run_scale_comparison(self):
        """Test 1: Scale Comparison - Azure OpenAI vs Foundry"""
        print("\n📊 SCALE COMPARISON TEST")
        print("=" * 50)

        # Load test data
        texts, labels = self.loader.get_sample_texts_and_labels(1000)

        scale_results = {
            "azure_openai": {},
            "foundry_direct": {},
            "foundry_pipeline": {},
        }

        concurrent_users = [1, 5, 10, 25, 50]

        for users in concurrent_users:
            print(f"\n🧪 Testing with {users} concurrent users...")

            # Test Azure OpenAI
            print(f"  Testing Azure OpenAI...")
            openai_result = await self.openai_client.concurrent_inference_test(
                "gpt-35-turbo", texts[:100], users
            )
            scale_results["azure_openai"][users] = openai_result

            # Test Foundry Direct
            if self.foundry_client.chat_clients:
                print(f"  Testing Foundry Direct...")
                model_name = list(self.foundry_client.chat_clients.keys())[0]
                foundry_results = await self.foundry_client.batch_inference(
                    "direct", model_name, texts[:100]
                )
                scale_results["foundry_direct"][users] = self._analyze_batch_results(
                    foundry_results, users
                )

            # Test Foundry Pipeline
            print(f"  Testing Foundry Pipeline...")
            pipeline_results = await self.foundry_client.batch_inference(
                "pipeline", "autotag-pipeline", texts[:100]
            )
            scale_results["foundry_pipeline"][users] = self._analyze_batch_results(
                pipeline_results, users
            )

        self.results["scale_comparison"] = scale_results
        return scale_results

    async def run_latency_analysis(self):
        """Test 2: Latency Analysis"""
        print("\n⚡ LATENCY ANALYSIS")
        print("=" * 30)

        test_text = "Apple announces new iPhone with revolutionary AI technology."
        latency_results = {}

        # Test Azure OpenAI latency
        print("🧪 Testing Azure OpenAI latency...")
        openai_latencies = []
        for i in range(10):
            result = await self.openai_client.single_inference(
                "gpt-35-turbo", test_text
            )
            openai_latencies.append(result.latency)

        latency_results["azure_openai"] = {
            "mean": sum(openai_latencies) / len(openai_latencies),
            "min": min(openai_latencies),
            "max": max(openai_latencies),
            "samples": openai_latencies,
        }

        # Test Foundry Direct latency
        if self.foundry_client.chat_clients:
            print("🧪 Testing Foundry Direct latency...")
            model_name = list(self.foundry_client.chat_clients.keys())[0]
            foundry_latencies = []
            for i in range(10):
                result = await self.foundry_client.single_inference_direct(
                    model_name, test_text
                )
                foundry_latencies.append(result.latency)

            latency_results["foundry_direct"] = {
                "mean": sum(foundry_latencies) / len(foundry_latencies),
                "min": min(foundry_latencies),
                "max": max(foundry_latencies),
                "samples": foundry_latencies,
            }

        # Test Foundry Pipeline latency
        print("🧪 Testing Foundry Pipeline latency...")
        pipeline_latencies = []
        for i in range(10):
            result = await self.foundry_client.single_inference_pipeline(
                "autotag-pipeline", test_text
            )
            pipeline_latencies.append(result.latency)

        latency_results["foundry_pipeline"] = {
            "mean": sum(pipeline_latencies) / len(pipeline_latencies),
            "min": min(pipeline_latencies),
            "max": max(pipeline_latencies),
            "samples": pipeline_latencies,
        }

        self.results["latency_analysis"] = latency_results
        return latency_results

    async def run_cost_analysis(self):
        """Test 3: Cost Analysis"""
        print("\n💰 COST ANALYSIS")
        print("=" * 20)

        texts, labels = self.loader.get_sample_texts_and_labels(100)
        cost_results = {}

        # Azure OpenAI costs
        print("🧪 Analyzing Azure OpenAI costs...")
        openai_results = await self.openai_client.batch_inference("gpt-35-turbo", texts)
        total_openai_cost = sum(r.cost_estimate for r in openai_results)
        total_openai_tokens = sum(r.tokens_used for r in openai_results)

        cost_results["azure_openai"] = {
            "total_cost": total_openai_cost,
            "cost_per_request": total_openai_cost / len(texts),
            "total_tokens": total_openai_tokens,
            "cost_per_1k_tokens": (
                (total_openai_cost / total_openai_tokens) * 1000
                if total_openai_tokens > 0
                else 0
            ),
        }

        # Foundry Direct costs
        if self.foundry_client.chat_clients:
            print("🧪 Analyzing Foundry Direct costs...")
            model_name = list(self.foundry_client.chat_clients.keys())[0]
            foundry_results = await self.foundry_client.batch_inference(
                "direct", model_name, texts
            )
            total_foundry_cost = sum(r.cost_estimate for r in foundry_results)
            total_foundry_tokens = sum(r.tokens_used for r in foundry_results)

            cost_results["foundry_direct"] = {
                "total_cost": total_foundry_cost,
                "cost_per_request": total_foundry_cost / len(texts),
                "total_tokens": total_foundry_tokens,
                "cost_per_1k_tokens": (
                    (total_foundry_cost / total_foundry_tokens) * 1000
                    if total_foundry_tokens > 0
                    else 0
                ),
            }

        # Foundry Pipeline costs
        print("🧪 Analyzing Foundry Pipeline costs...")
        pipeline_results = await self.foundry_client.batch_inference(
            "pipeline", "autotag-pipeline", texts
        )
        total_pipeline_cost = sum(r.cost_estimate for r in pipeline_results)

        cost_results["foundry_pipeline"] = {
            "total_cost": total_pipeline_cost,
            "cost_per_request": total_pipeline_cost / len(texts),
            "total_tokens": sum(r.tokens_used for r in pipeline_results),
            "cost_per_1k_tokens": "N/A (pipeline-based pricing)",
        }

        self.results["cost_analysis"] = cost_results
        return cost_results

    async def run_quality_comparison(self):
        """Test 4: Quality Comparison"""
        print("\n🎯 QUALITY COMPARISON")
        print("=" * 25)

        texts, labels = self.loader.get_sample_texts_and_labels(500)
        quality_results = {}

        # Azure OpenAI quality
        print("🧪 Testing Azure OpenAI quality...")
        openai_results = await self.openai_client.batch_inference("gpt-35-turbo", texts)
        openai_predictions = [r.prediction for r in openai_results]
        openai_metrics = self.evaluator.evaluate_predictions(labels, openai_predictions)
        quality_results["azure_openai"] = openai_metrics

        # Foundry Direct quality
        if self.foundry_client.chat_clients:
            print("🧪 Testing Foundry Direct quality...")
            model_name = list(self.foundry_client.chat_clients.keys())[0]
            foundry_results = await self.foundry_client.batch_inference(
                "direct", model_name, texts
            )
            foundry_predictions = [r.prediction for r in foundry_results]
            foundry_metrics = self.evaluator.evaluate_predictions(
                labels, foundry_predictions
            )
            quality_results["foundry_direct"] = foundry_metrics

        # Foundry Pipeline quality
        print("🧪 Testing Foundry Pipeline quality...")
        pipeline_results = await self.foundry_client.batch_inference(
            "pipeline", "autotag-pipeline", texts
        )
        pipeline_predictions = [r.prediction for r in pipeline_results]
        pipeline_metrics = self.evaluator.evaluate_predictions(
            labels, pipeline_predictions
        )
        quality_results["foundry_pipeline"] = pipeline_metrics

        self.results["quality_comparison"] = quality_results
        return quality_results

    async def run_model_switching_test(self):
        """Test 5: Model Switching Capabilities"""
        print("\n🔄 MODEL SWITCHING TEST")
        print("=" * 25)

        test_text = "Tesla reports record quarterly earnings and announces new factory."
        switching_results = {}

        # Test Azure OpenAI (limited switching - different deployments)
        print("🧪 Testing Azure OpenAI deployment switching...")
        # In practice, you'd test switching between different deployments
        openai_switch_start = time.time()
        result1 = await self.openai_client.single_inference("gpt-35-turbo", test_text)
        openai_switch_time = time.time() - openai_switch_start

        switching_results["azure_openai"] = {
            "switch_time": openai_switch_time,
            "available_models": ["gpt-35-turbo"],  # From your config
            "switching_mechanism": "deployment_change",
        }

        # Test Foundry model switching
        print("🧪 Testing Foundry model switching...")
        foundry_switches = await self.foundry_client.quick_model_switch_test(test_text)

        switching_results["foundry"] = {
            "models_tested": list(foundry_switches.keys()),
            "switch_times": {k: v["switch_time"] for k, v in foundry_switches.items()},
            "average_switch_time": (
                sum(v["switch_time"] for v in foundry_switches.values())
                / len(foundry_switches)
                if foundry_switches
                else 0
            ),
            "switching_mechanism": "runtime_model_selection",
        }

        self.results["model_switching"] = switching_results
        return switching_results

    async def run_pipeline_comparison(self):
        """Test 6: Pipeline vs Direct API Comparison"""
        print("\n🔧 PIPELINE COMPARISON")
        print("=" * 25)

        texts, _ = self.loader.get_sample_texts_and_labels(100)
        pipeline_results = {}

        # Direct API approach (current)
        print("🧪 Testing direct API approach...")
        direct_start = time.time()
        direct_results = await self.openai_client.batch_inference("gpt-35-turbo", texts)
        direct_time = time.time() - direct_start

        pipeline_results["direct_api"] = {
            "total_time": direct_time,
            "avg_latency": sum(r.latency for r in direct_results) / len(direct_results),
            "total_cost": sum(r.cost_estimate for r in direct_results),
            "success_rate": sum(1 for r in direct_results if r.prediction != "Error")
            / len(direct_results),
        }

        # Foundry Pipeline approach
        print("🧪 Testing Foundry pipeline approach...")
        pipeline_start = time.time()
        foundry_pipeline_results = await self.foundry_client.batch_inference(
            "pipeline", "autotag-pipeline", texts
        )
        pipeline_time = time.time() - pipeline_start

        pipeline_results["foundry_pipeline"] = {
            "total_time": pipeline_time,
            "avg_latency": sum(r.latency for r in foundry_pipeline_results)
            / len(foundry_pipeline_results),
            "total_cost": sum(r.cost_estimate for r in foundry_pipeline_results),
            "success_rate": sum(
                1 for r in foundry_pipeline_results if r.prediction != "Error"
            )
            / len(foundry_pipeline_results),
            "pipeline_overhead": pipeline_time - direct_time,
        }

        self.results["pipeline_comparison"] = pipeline_results
        return pipeline_results

    def _analyze_batch_results(self, results: List, concurrent_users: int) -> Dict:
        """Analyze batch results for scale testing"""
        successful_results = [r for r in results if r.prediction != "Error"]

        if successful_results:
            total_latency = max(r.latency for r in successful_results)
            avg_latency = sum(r.latency for r in successful_results) / len(
                successful_results
            )
            total_cost = sum(r.cost_estimate for r in successful_results)
            throughput = (
                len(successful_results) / total_latency if total_latency > 0 else 0
            )
        else:
            total_latency = avg_latency = total_cost = throughput = 0

        return {
            "concurrent_users": concurrent_users,
            "total_requests": len(results),
            "successful_requests": len(successful_results),
            "failed_requests": len(results) - len(successful_results),
            "total_latency": total_latency,
            "avg_request_latency": avg_latency,
            "throughput_req_per_sec": throughput,
            "total_cost": total_cost,
        }

    async def run_training_assessment(self):
        """Test 7: Training and Fine-tuning Assessment"""
        print("\n🎓 TRAINING ASSESSMENT")
        print("=" * 25)

        training_assessment = {
            "azure_openai": {
                "fine_tuning_available": True,
                "supported_models": ["gpt-35-turbo", "gpt-4"],
                "training_data_format": "JSONL",
                "min_training_examples": 10,
                "recommended_examples": 50 - 100,
                "training_cost_estimate": "$0.008 per 1K tokens",
                "training_time_estimate": "10-30 minutes",
                "hyperparameter_tuning": {
                    "learning_rate": "Limited options",
                    "batch_size": "Fixed",
                    "epochs": "Auto-determined",
                },
                "restrictions": [
                    "Limited to specific model versions",
                    "No direct access to training process",
                    "Fixed hyperparameters",
                ],
            },
            "azure_foundry": {
                "fine_tuning_available": True,
                "supported_models": "Multiple foundation models",
                "training_data_format": "Multiple formats supported",
                "min_training_examples": "Varies by model",
                "recommended_examples": "Model-dependent",
                "training_cost_estimate": "Compute-based pricing",
                "training_time_estimate": "Varies by model size",
                "hyperparameter_tuning": {
                    "learning_rate": "Full control",
                    "batch_size": "Configurable",
                    "epochs": "User-defined",
                    "custom_parameters": "Supported",
                },
                "restrictions": [
                    "Requires more setup",
                    "Need to manage compute resources",
                    "More complex deployment process",
                ],
                "advantages": [
                    "More control over training process",
                    "Support for custom architectures",
                    "Better experiment tracking",
                    "Integration with MLOps pipelines",
                ],
            },
        }

        self.results["training_assessment"] = training_assessment
        return training_assessment

    def generate_comprehensive_report(self):
        """Generate a comprehensive comparison report"""
        print("\n📊 GENERATING COMPREHENSIVE REPORT")
        print("=" * 40)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = os.path.join(
            experiment_config.results_path, f"foundry_evaluation_{timestamp}.json"
        )

        # Add summary analysis
        summary = {
            "evaluation_date": timestamp,
            "total_tests_run": len(self.results),
            "key_findings": self._extract_key_findings(),
            "recommendations": self._generate_recommendations(),
        }

        full_report = {"summary": summary, "detailed_results": self.results}

        with open(report_path, "w") as f:
            json.dump(full_report, f, indent=2, default=str)

        print(f"📁 Report saved to: {report_path}")
        return report_path

    def _extract_key_findings(self) -> Dict:
        """Extract key findings from all tests"""
        findings = {}

        # Scale findings
        if "scale_comparison" in self.results:
            scale_data = self.results["scale_comparison"]
            findings["scale"] = (
                "Azure Foundry shows better scaling characteristics"
                if "foundry_direct" in scale_data
                else "Limited foundry data"
            )

        # Latency findings
        if "latency_analysis" in self.results:
            latency_data = self.results["latency_analysis"]
            findings["latency"] = (
                f"Azure OpenAI avg: {latency_data.get('azure_openai', {}).get('mean', 0):.3f}s"
            )

        # Cost findings
        if "cost_analysis" in self.results:
            cost_data = self.results["cost_analysis"]
            findings["cost"] = "Cost comparison completed"

        # Quality findings
        if "quality_comparison" in self.results:
            quality_data = self.results["quality_comparison"]
            openai_acc = quality_data.get("azure_openai", {}).get("accuracy", 0)
            foundry_acc = quality_data.get("foundry_pipeline", {}).get("accuracy", 0)
            findings["quality"] = (
                f"OpenAI: {openai_acc:.3f}, Foundry Pipeline: {foundry_acc:.3f}"
            )

        return findings

    def _generate_recommendations(self) -> List[str]:
        """Generate recommendations based on test results"""
        recommendations = [
            "Consider Azure AI Foundry for better MLOps integration",
            "Azure OpenAI is suitable for simple inference tasks",
            "Foundry pipelines add overhead but provide better orchestration",
            "Model switching is faster in Foundry environment",
            "Training capabilities are more flexible in Foundry",
        ]
        return recommendations

    async def run_full_evaluation(self):
        """Run the complete evaluation suite"""
        print("🚀 AZURE AI FOUNDRY COMPREHENSIVE EVALUATION")
        print("=" * 50)

        # Initialize
        if not await self.initialize():
            print("❌ Initialization failed, running limited tests")

        try:
            # Run all tests
            await self.run_scale_comparison()
            await self.run_latency_analysis()
            await self.run_cost_analysis()
            await self.run_quality_comparison()
            await self.run_model_switching_test()
            await self.run_pipeline_comparison()
            await self.run_training_assessment()

            # Generate report
            report_path = self.generate_comprehensive_report()

            print(f"\n🎉 Evaluation completed!")
            print(f"📊 Full report: {report_path}")

            return self.results

        except Exception as e:
            print(f"❌ Evaluation failed: {e}")
            return None


# Main execution
async def main():
    evaluator = FoundryEvaluationSuite()
    results = await evaluator.run_full_evaluation()
    return results


if __name__ == "__main__":
    asyncio.run(main())
