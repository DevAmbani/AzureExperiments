# src/models/foundry_client.py
import asyncio
import time
import logging
from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import ConnectionType
from azure.identity import DefaultAzureCredential
from azure.ai.inference import ChatCompletionsClient
from azure.ai.inference.models import SystemMessage, UserMessage
from ..config.settings import azure_config


@dataclass
class FoundryResult:
    text: str
    prediction: str
    confidence: float
    latency: float
    tokens_used: int
    cost_estimate: float
    model_used: str
    pipeline_used: Optional[str] = None


class AzureFoundryClient:
    def __init__(self):
        # Initialize Azure AI Foundry client
        self.credential = DefaultAzureCredential()

        # Project client for Azure AI Foundry
        self.project_client = AIProjectClient(
            endpoint=f"https://{azure_config.project_name}.cognitiveservices.azure.com",
            credential=self.credential,
            subscription_id=azure_config.subscription_id,
            resource_group_name=azure_config.resource_group,
        )

        self.logger = logging.getLogger(__name__)

        # Available models in Azure AI Foundry
        self.available_models = {}
        self.pipelines = {}

        # Cost estimates (approximate)
        self.foundry_pricing = {
            "gpt-4o": {"input": 0.005, "output": 0.015},
            "gpt-4o-mini": {"input": 0.00015, "output": 0.0006},
            "gpt-35-turbo": {"input": 0.0015, "output": 0.002},
            "text-classification": {"per_request": 0.001},  # Estimated
        }

    async def initialize(self):
        """Initialize connections and discover available models"""
        try:
            # Get available connections
            connections = self.project_client.connections.list()

            for connection in connections:
                if connection.connection_type == ConnectionType.AZURE_OPEN_AI:
                    # Set up OpenAI connection
                    self.available_models[connection.name] = connection
                elif connection.connection_type == ConnectionType.COGNITIVE_SEARCH:
                    # Search connection for RAG if needed
                    pass

            # Initialize chat clients for each model
            self.chat_clients = {}
            for model_name, connection in self.available_models.items():
                try:
                    client = ChatCompletionsClient(
                        endpoint=connection.target, credential=self.credential
                    )
                    self.chat_clients[model_name] = client
                except Exception as e:
                    self.logger.warning(f"Failed to initialize {model_name}: {e}")

            print(f"✅ Initialized {len(self.chat_clients)} Foundry models")
            return True

        except Exception as e:
            self.logger.error(f"Failed to initialize Foundry client: {e}")
            return False

    def create_classification_prompt(self, text: str) -> List:
        """Create messages for AG News classification"""
        system_msg = SystemMessage(
            content="""You are a news article classifier. 
Classify articles into exactly one of these categories:
- World: International news, politics, conflicts
- Sports: All sports-related news  
- Business: Financial, corporate, economic news
- Science/Technology: Tech, science, research news

Respond with only the category name."""
        )

        user_msg = UserMessage(content=f"Classify this article: {text}")

        return [system_msg, user_msg]

    async def single_inference_direct(
        self, model_name: str, text: str
    ) -> FoundryResult:
        """Direct model inference without pipelines"""
        start_time = time.time()

        try:
            if model_name not in self.chat_clients:
                raise ValueError(f"Model {model_name} not available")

            client = self.chat_clients[model_name]
            messages = self.create_classification_prompt(text)

            response = await client.complete(
                messages=messages, max_tokens=50, temperature=0.1
            )

            latency = time.time() - start_time
            prediction = response.choices[0].message.content.strip()

            # Estimate cost and tokens
            tokens_used = len(text.split()) * 1.3  # Rough estimate
            cost = self._estimate_cost(model_name, tokens_used)

            return FoundryResult(
                text=text,
                prediction=prediction,
                confidence=1.0,
                latency=latency,
                tokens_used=int(tokens_used),
                cost_estimate=cost,
                model_used=model_name,
            )

        except Exception as e:
            self.logger.error(f"Direct inference failed for {model_name}: {e}")
            return FoundryResult(
                text=text,
                prediction="Error",
                confidence=0.0,
                latency=time.time() - start_time,
                tokens_used=0,
                cost_estimate=0.0,
                model_used=model_name,
            )

    async def single_inference_pipeline(
        self, pipeline_name: str, text: str
    ) -> FoundryResult:
        """Pipeline-based inference"""
        start_time = time.time()

        try:
            # Use Azure AI Foundry pipeline
            # This would use the project's deployed pipelines

            # For now, simulate pipeline overhead
            await asyncio.sleep(0.1)  # Pipeline overhead simulation

            # Execute pipeline
            result = await self._execute_pipeline(pipeline_name, text)

            latency = time.time() - start_time

            return FoundryResult(
                text=text,
                prediction=result.get("prediction", "Error"),
                confidence=result.get("confidence", 0.0),
                latency=latency,
                tokens_used=result.get("tokens", 0),
                cost_estimate=result.get("cost", 0.0),
                model_used=result.get("model", "pipeline"),
                pipeline_used=pipeline_name,
            )

        except Exception as e:
            self.logger.error(f"Pipeline inference failed: {e}")
            return FoundryResult(
                text=text,
                prediction="Error",
                confidence=0.0,
                latency=time.time() - start_time,
                tokens_used=0,
                cost_estimate=0.0,
                model_used="pipeline",
                pipeline_used=pipeline_name,
            )

    async def _execute_pipeline(self, pipeline_name: str, text: str) -> Dict:
        """Execute a specific pipeline"""
        # This would integrate with Azure AI Foundry pipelines
        # For demonstration, we'll simulate different pipeline types

        if "autotag" in pipeline_name.lower():
            return await self._autotag_pipeline(text)
        elif "classification" in pipeline_name.lower():
            return await self._classification_pipeline(text)
        else:
            return {"prediction": "Error", "confidence": 0.0}

    async def _autotag_pipeline(self, text: str) -> Dict:
        """Simulate Azure AI Foundry auto-tagging"""
        # This would use the actual auto-tagging model from Azure AI Foundry

        # Simulate processing
        await asyncio.sleep(0.05)

        # Simple rule-based classification for simulation
        text_lower = text.lower()
        if any(
            word in text_lower for word in ["sports", "game", "team", "player", "match"]
        ):
            prediction = "Sports"
            confidence = 0.9
        elif any(
            word in text_lower
            for word in ["business", "company", "market", "financial"]
        ):
            prediction = "Business"
            confidence = 0.85
        elif any(
            word in text_lower
            for word in ["technology", "tech", "ai", "computer", "software"]
        ):
            prediction = "Science/Technology"
            confidence = 0.88
        else:
            prediction = "World"
            confidence = 0.7

        return {
            "prediction": prediction,
            "confidence": confidence,
            "tokens": len(text.split()),
            "cost": 0.001,
            "model": "autotag-foundry",
        }

    async def _classification_pipeline(self, text: str) -> Dict:
        """Simulate custom classification pipeline"""
        # This would use a deployed classification model in Azure AI Foundry

        # Use the first available chat model
        if self.chat_clients:
            model_name = list(self.chat_clients.keys())[0]
            result = await self.single_inference_direct(model_name, text)
            return {
                "prediction": result.prediction,
                "confidence": result.confidence,
                "tokens": result.tokens_used,
                "cost": result.cost_estimate,
                "model": model_name,
            }
        else:
            return {"prediction": "Error", "confidence": 0.0}

    def _estimate_cost(self, model_name: str, tokens: int) -> float:
        """Estimate cost for model usage"""
        # Map model names to pricing
        for pricing_key, pricing in self.foundry_pricing.items():
            if pricing_key.lower() in model_name.lower():
                if "per_request" in pricing:
                    return pricing["per_request"]
                else:
                    # Assume 80% input, 20% output tokens
                    input_tokens = tokens * 0.8
                    output_tokens = tokens * 0.2
                    return (input_tokens / 1000 * pricing["input"]) + (
                        output_tokens / 1000 * pricing["output"]
                    )

        return 0.001  # Default estimate

    async def batch_inference(
        self, method: str, model_or_pipeline: str, texts: List[str]
    ) -> List[FoundryResult]:
        """Batch processing with different methods"""
        if method == "direct":
            tasks = [
                self.single_inference_direct(model_or_pipeline, text) for text in texts
            ]
        elif method == "pipeline":
            tasks = [
                self.single_inference_pipeline(model_or_pipeline, text)
                for text in texts
            ]
        else:
            raise ValueError(f"Unknown method: {method}")

        results = await asyncio.gather(*tasks, return_exceptions=True)
        return [r for r in results if isinstance(r, FoundryResult)]

    async def quick_model_switch_test(self, text: str) -> Dict[str, FoundryResult]:
        """Test switching between different models quickly"""
        results = {}

        for model_name in self.chat_clients.keys():
            start_time = time.time()
            result = await self.single_inference_direct(model_name, text)
            switch_time = time.time() - start_time

            results[model_name] = {"result": result, "switch_time": switch_time}

        return results

    def get_available_models(self) -> List[str]:
        """Get list of available models"""
        return list(self.chat_clients.keys())

    def get_available_pipelines(self) -> List[str]:
        """Get list of available pipelines"""
        # This would query actual pipelines from Azure AI Foundry
        return ["autotag-pipeline", "classification-pipeline", "custom-pipeline"]
