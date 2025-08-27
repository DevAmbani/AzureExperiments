import asyncio
import pandas as pd
from typing import Dict, List
import json
import os
from datetime import datetime

from ..data.loader import AGNewsLoader
from ..models.azure_client import AzureOpenAIClient
from ..models.evaluator import ModelEvaluator
from ..config.settings import model_config, experiment_config

class ClassificationExperiment:
    def __init__(self):
        self.loader = AGNewsLoader()
        self.client = AzureOpenAIClient()
        self.evaluator = ModelEvaluator()
        self.results = {}
        
        # Ensure results directory exists
        os.makedirs(experiment_config.results_path, exist_ok=True)
    
    async def run_baseline_test(self):
        """Run baseline classification test"""
        print("Starting baseline classification test...")
        
        # Load data and create samples
        _, test_df = self.loader.load_existing_data()
        samples = self.loader.create_experiment_samples(test_df, experiment_config.test_sizes)
        
        results = {}
        
        for deployment_name in model_config.deployments_to_test:
            print(f"\n🤖 Testing deployment: {deployment_name}")
            model_results = {}
            
            for sample_name, sample_df in samples.items():
                sample_size = len(sample_df)
                print(f"  📊 Testing with {sample_size} samples...")
                
                texts = sample_df['text'].tolist()
                true_labels = sample_df['category_name'].tolist()
                
                try:
                    # Run inference
                    inference_results = await self.client.batch_inference(deployment_name, texts)
                    
                    # Extract predictions
                    predictions = [r.prediction for r in inference_results]
                    
                    # Evaluate results
                    eval_metrics = self.evaluator.evaluate_predictions(true_labels, predictions)
                    
                    # Calculate costs and latency
                    avg_latency = sum(r.latency for r in inference_results) / len(inference_results) if inference_results else 0
                    total_cost = sum(r.cost_estimate for r in inference_results)
                    avg_tokens = sum(r.tokens_used for r in inference_results) / len(inference_results) if inference_results else 0
                    
                    model_results[sample_name] = {
                        "sample_size": sample_size,
                        "accuracy": eval_metrics["accuracy"],
                        "weighted_f1": eval_metrics["weighted_f1"],
                        "per_class_metrics": eval_metrics["per_class_metrics"],
                        "avg_latency": avg_latency,
                        "total_cost": total_cost,
                        "cost_per_sample": total_cost / len(inference_results) if inference_results else 0,
                        "avg_tokens_per_sample": avg_tokens,
                        "samples_processed": len(inference_results),
                        "successful_rate": len(inference_results) / len(texts),
                        "confusion_matrix": eval_metrics["confusion_matrix"]
                    }
                    
                    print(f"    ✅ Accuracy: {eval_metrics['accuracy']:.3f}")
                    print(f"    ⏱️  Avg Latency: {avg_latency:.3f}s")
                    print(f"    💰 Total Cost: ${total_cost:.4f}")
                    print(f"    🎯 F1-Score: {eval_metrics['weighted_f1']:.3f}")
                    
                except Exception as e:
                    print(f"    ❌ Error testing {deployment_name} with {sample_size} samples: {e}")
                    model_results[sample_name] = {
                        "error": str(e),
                        "sample_size": sample_size
                    }
            
            results[deployment_name] = model_results
        
        self.results['baseline'] = results
        self._save_results('baseline_results')
        return results
    
    async def run_scale_test(self):
        """Run scale/concurrency test"""
        print("\n🚀 Starting scale test...")
        
        # Use medium-sized sample for scale testing
        texts, labels = self.loader.get_sample_texts_and_labels(1000)
        
        results = {}
        
        for deployment_name in model_config.deployments_to_test:
            print(f"\n🤖 Testing deployment: {deployment_name}")
            model_results = {}
            
            for concurrent_users in experiment_config.concurrent_users:
                print(f"  👥 Testing with {concurrent_users} concurrent users...")
                
                try:
                    result = await self.client.concurrent_inference_test(
                        deployment_name, texts[:500], concurrent_users  # Use subset for faster testing
                    )
                    
                    model_results[f"concurrent_{concurrent_users}"] = result
                    
                    print(f"    ⚡ Throughput: {result['throughput_rps']:.2f} RPS")
                    print(f"    ⏱️  Avg Latency: {result['avg_latency_per_sample']:.3f}s")
                    print(f"    ✅ Success Rate: {result['successful_predictions']}/{result['total_samples']}")
                    
                except Exception as e:
                    print(f"    ❌ Error with {concurrent_users} users: {e}")
                    model_results[f"concurrent_{concurrent_users}"] = {"error": str(e)}
            
            results[deployment_name] = model_results
        
        self.results['scale'] = results
        self._save_results('scale_results')
        return results
    
    def _save_results(self, filename: str):
        """Save results to JSON file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = os.path.join(experiment_config.results_path, f"{filename}_{timestamp}.json")
        
        # Convert any numpy types to native Python types for JSON serialization
        results_serializable = self._make_serializable(self.results)
        
        with open(filepath, 'w') as f:
            json.dump(results_serializable, f, indent=2, default=str)
        
        print(f"📁 Results saved to: {filepath}")
    
    def _make_serializable(self, obj):
        """Convert numpy types to Python native types for JSON serialization"""
        if isinstance(obj, dict):
            return {key: self._make_serializable(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._make_serializable(item) for item in obj]
        elif hasattr(obj, 'item'):  # numpy scalars
            return obj.item()
        elif hasattr(obj, 'tolist'):  # numpy arrays
            return obj.tolist()
        else:
            return obj
    
    async def run_full_experiment(self):
        """Run complete experiment suite"""
        print("🧪 Starting full Azure OpenAI experiment suite...")
        
        # Run all tests
        await self.run_baseline_test()
        await self.run_scale_test()
        
        print("\n🎉 Experiment completed!")
        print(f"📊 Results saved in: {experiment_config.results_path}")
        
        return self.results

# Main execution function
async def main():
    experiment = ClassificationExperiment()
    results = await experiment.run_full_experiment()
    return results

if __name__ == "__main__":
    asyncio.run(main())