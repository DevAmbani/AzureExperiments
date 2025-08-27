import os
import time
import asyncio
from dataclasses import dataclass
from typing import List, Dict, Any
import logging
from openai import AsyncAzureOpenAI
from ..config.settings import azure_config

@dataclass
class InferenceResult:
    text: str
    prediction: str
    confidence: float
    latency: float
    tokens_used: int
    cost_estimate: float

class AzureOpenAIClient:
    def __init__(self):
        # Get credentials from config
        self.api_key = azure_config.openai_key
        self.endpoint = azure_config.openai_endpoint
        
        if not self.api_key or not self.endpoint:
            raise ValueError("AZURE_OPENAI_KEY and AZURE_OPENAI_ENDPOINT must be set in .env file")
        
        # Initialize Azure OpenAI client
        self.client = AsyncAzureOpenAI(
            api_key=self.api_key,
            api_version="2024-02-15-preview",
            azure_endpoint=self.endpoint
        )
        
        # Model pricing (cost per 1K tokens in USD) - Azure OpenAI pricing
        self.model_pricing = {
            "gpt-4": {"input": 0.03, "output": 0.06},
            "gpt-4-turbo": {"input": 0.01, "output": 0.03},
            "gpt-35-turbo": {"input": 0.0015, "output": 0.002},
            "gpt-4o": {"input": 0.005, "output": 0.015},
            "gpt-4o-mini": {"input": 0.00015, "output": 0.0006}
        }
        
        self.logger = logging.getLogger(__name__)
    
    def create_classification_prompt(self, text: str) -> str:
        """Create a prompt for AG News classification"""
        return f"""Classify the following news article into one of these categories:
- World: International news, politics, conflicts
- Sports: All sports-related news
- Business: Financial, corporate, economic news  
- Science/Technology: Tech, science, research news

Article: {text}

Respond with only the category name: World, Sports, Business, or Science/Technology"""
    
    async def single_inference(self, deployment_name: str, text: str) -> InferenceResult:
        """Perform single model inference"""
        start_time = time.time()
        
        try:
            prompt = self.create_classification_prompt(text)
            
            response = await self.client.chat.completions.create(
                model=deployment_name,  # This is the deployment name in Azure
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=50,
                temperature=0.1
            )
            
            end_time = time.time()
            latency = end_time - start_time
            
            prediction = response.choices[0].message.content.strip()
            
            # Extract token usage
            usage = response.usage
            input_tokens = usage.prompt_tokens
            output_tokens = usage.completion_tokens
            total_tokens = usage.total_tokens
            
            # Calculate cost (use base model name for pricing)
            base_model = self.get_base_model_name(deployment_name)
            pricing = self.model_pricing.get(base_model, {"input": 0.001, "output": 0.002})
            cost = (input_tokens * pricing["input"] / 1000) + (output_tokens * pricing["output"] / 1000)
            
            return InferenceResult(
                text=text,
                prediction=prediction,
                confidence=1.0,
                latency=latency,
                tokens_used=total_tokens,
                cost_estimate=cost
            )
            
        except Exception as e:
            self.logger.error(f"Inference error with {deployment_name}: {e}")
            return InferenceResult(
                text=text,
                prediction="Error",
                confidence=0.0,
                latency=time.time() - start_time,
                tokens_used=0,
                cost_estimate=0.0
            )
    
    def get_base_model_name(self, deployment_name: str) -> str:
        """Map deployment name to base model for pricing"""
        deployment_lower = deployment_name.lower()
        if "gpt-4o-mini" in deployment_lower:
            return "gpt-4o-mini"
        elif "gpt-4o" in deployment_lower:
            return "gpt-4o"
        elif "gpt-4-turbo" in deployment_lower or "gpt4-turbo" in deployment_lower:
            return "gpt-4-turbo"
        elif "gpt-4" in deployment_lower or "gpt4" in deployment_lower:
            return "gpt-4"
        elif "gpt-35-turbo" in deployment_lower or "gpt35" in deployment_lower:
            return "gpt-35-turbo"
        else:
            return "gpt-35-turbo"  # default fallback
    
    async def batch_inference(self, deployment_name: str, texts: List[str]) -> List[InferenceResult]:
        """Perform batch inference"""
        tasks = [self.single_inference(deployment_name, text) for text in texts]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return [r for r in results if isinstance(r, InferenceResult)]
    
    async def concurrent_inference_test(self, deployment_name: str, texts: List[str], 
                                      concurrent_users: int) -> Dict[str, Any]:
        """Test concurrent inference performance"""
        start_time = time.time()
        
        # Distribute texts across concurrent users
        batch_size = max(1, len(texts) // concurrent_users)
        batches = [texts[i:i + batch_size] for i in range(0, len(texts), batch_size)]
        
        # Run concurrent batches
        tasks = [self.batch_inference(deployment_name, batch) for batch in batches[:concurrent_users]]
        batch_results = await asyncio.gather(*tasks)
        
        end_time = time.time()
        total_latency = end_time - start_time
        
        # Flatten results
        all_results = []
        for batch_result in batch_results:
            all_results.extend(batch_result)
        
        return {
            "model": deployment_name,
            "concurrent_users": concurrent_users,
            "total_samples": len(texts),
            "successful_predictions": len(all_results),
            "total_latency": total_latency,
            "avg_latency_per_sample": total_latency / len(all_results) if all_results else 0,
            "throughput_rps": len(all_results) / total_latency if total_latency > 0 else 0,
            "total_cost": sum(r.cost_estimate for r in all_results),
            "results": all_results
        }