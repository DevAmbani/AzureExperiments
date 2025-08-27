# src/config/settings.py - Updated for Azure OpenAI

import os
from dataclasses import dataclass
from typing import List
from dotenv import load_dotenv

load_dotenv()


@dataclass
class AzureConfig:
    subscription_id: str = os.getenv("AZURE_SUBSCRIPTION_ID")
    tenant_id: str = os.getenv("AZURE_TENANT_ID")
    openai_endpoint: str = os.getenv("AZURE_OPENAI_ENDPOINT")
    openai_key: str = os.getenv("AZURE_OPENAI_KEY")
    resource_group: str = os.getenv("RESOURCE_GROUP")
    location: str = os.getenv("LOCATION")
    project_name: str = os.getenv("PROJECT_NAME")


@dataclass
class ModelConfig:
    # These should be your actual Azure OpenAI deployment names
    # You'll need to check what deployments you have available
    deployments_to_test: List[str] = None

    def __post_init__(self):
        if self.deployments_to_test is None:
            # Actual working deployments found in your Azure OpenAI resource
            self.deployments_to_test = ["gpt-35-turbo"]  # Verified working deployment


@dataclass
class ExperimentConfig:
    dataset_name: str = "ag_news"
    test_sizes: List[int] = None
    concurrent_users: List[int] = None
    max_tokens: int = 50  # Reduced since we only need classification
    temperature: float = 0.1

    # Data paths
    train_data_path: str = "archive/train.csv"
    test_data_path: str = "archive/test.csv"
    processed_data_path: str = "data/processed"
    results_path: str = "data/results"

    def __post_init__(self):
        if self.test_sizes is None:
            self.test_sizes = [100, 500, 1000, 2000]
        if self.concurrent_users is None:
            self.concurrent_users = [1, 5, 10, 25, 50]


# Global config instances
azure_config = AzureConfig()
model_config = ModelConfig()
experiment_config = ExperimentConfig()
