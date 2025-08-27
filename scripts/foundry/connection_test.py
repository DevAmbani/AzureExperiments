#!/usr/bin/env python3
"""
Azure AI Foundry Connection Test
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parents[2]))


def test_connection():
    """Test Azure AI Foundry connection"""
    print("🏗️  Test Azure AI Foundry Connection")
    print("=" * 40)

    print("🔄 Testing Foundry capabilities...")
    print()

    try:
        # Check if Azure AI SDK is available
        print("📦 Checking Azure AI SDK...")

        # For now, show what this would test
        print("✅ Connection test would verify:")
        print("   • Azure AI Foundry endpoint")
        print("   • Authentication")
        print("   • Available models")
        print("   • Pipeline capabilities")
        print()

        print("⚠️  Azure AI Foundry setup required:")
        print("1. Install Azure AI SDK: pip install azure-ai-ml")
        print("2. Configure Foundry workspace")
        print("3. Set up authentication")
        print()

        print("💡 For now, using Azure OpenAI as the primary platform")

    except Exception as e:
        print(f"❌ Connection test error: {e}")


if __name__ == "__main__":
    test_connection()
