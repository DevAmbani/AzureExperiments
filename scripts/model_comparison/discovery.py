#!/usr/bin/env python3
"""
Model Discovery - Find available deployments
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parents[2]))

from openai import AsyncAzureOpenAI
from src.config.settings import azure_config


async def discover_deployments():
    """Discover all working deployment names"""
    print("🔍 Discovering Azure OpenAI Deployments")
    print("=" * 40)

    client = AsyncAzureOpenAI(
        api_key=azure_config.openai_key,
        api_version="2024-02-15-preview",
        azure_endpoint=azure_config.openai_endpoint,
    )

    # Test many possible deployment name patterns
    possible_names = [
        # Known working
        "gpt-35-turbo",
        # Common Azure patterns
        "gpt-4o",
        "gpt-4.1-mini",
        "o1-mini",
        "gpt-4o-mini",
        "gpt4o",
        "o1mini",
        "gpt-4-mini",
        "gpt4-mini",
        "gpt-4-turbo",
        "gpt-4-turbo-preview",
    ]

    working_deployments = {}

    for name in possible_names:
        try:
            response = await client.chat.completions.create(
                model=name,
                messages=[{"role": "user", "content": "Test"}],
                max_tokens=3,
                temperature=0,
            )

            # Get model info from response
            model_info = getattr(response, "model", "unknown")

            print(f"✅ {name} -> {model_info}")
            working_deployments[name] = model_info

        except Exception as e:
            error_msg = str(e)
            if "DeploymentNotFound" in error_msg:
                print(f"❌ {name} - Not deployed")
            elif "quota" in error_msg.lower():
                print(f"⚠️  {name} - Quota limit (but exists!)")
                working_deployments[name] = "quota_limited"
            else:
                print(f"❓ {name} - {error_msg[:50]}...")

    print(f"\n🏆 DISCOVERED DEPLOYMENTS")
    print("=" * 40)

    if working_deployments:
        print("✅ Working deployments found:")
        for deployment, model in working_deployments.items():
            print(f"   • '{deployment}' -> {model}")

        print(f"\n📝 Available for testing:")
        for deployment in working_deployments.keys():
            print(f"   • {deployment}")

    else:
        print("❌ No deployments found")
        print("💡 Check Azure Portal for deployment status")

    return working_deployments


def discover_deployments_sync():
    """Synchronous wrapper for discover_deployments"""
    return asyncio.run(discover_deployments())


if __name__ == "__main__":
    asyncio.run(discover_deployments())
