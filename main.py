#!/usr/bin/env python3
"""
Azure AI Experiments - Main Entry Point
Consolidated interface for all Azure OpenAI and AI Foundry experiments
"""

import sys
import os
import asyncio
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))


def show_main_menu():
    """Display main menu"""
    print("🚀 Azure AI Experiments Suite")
    print("=" * 50)
    print()
    print("📊 MODEL COMPARISON & ANALYSIS:")
    print("   1. Quick model test (all deployed models)")
    print("   2. Comprehensive model comparison")
    print("   3. Performance benchmarking")
    print("   4. Discover available deployments")
    print()
    print("🎯 FINE-TUNING:")
    print("   5. Prepare fine-tuning data")
    print("   6. Run fine-tuning job")
    print("   7. Evaluate fine-tuned models")
    print()
    print("🏗️  AZURE AI FOUNDRY:")
    print("   8. Test Foundry connection")
    print("   9. Foundry vs OpenAI comparison")
    print("   10. Run complete Foundry evaluation")
    print()
    print("🏛️  ARCHITECTURE COMPARISON:")
    print("   11. Cloud vs Local Architecture Analysis")
    print("   12. Quick Cloud Performance Test")
    print()
    print("📋 REPORTS & DOCUMENTATION:")
    print("   13. Generate comprehensive report")
    print("   14. View experiment results summary")
    print("   15. Show documentation")
    print()
    print("🛠️  UTILITIES:")
    print("   16. Test basic connection")
    print("   17. Clean up temporary files")
    print("   18. Show project structure")
    print()
    print("   0. Exit")
    print()


def model_comparison_menu():
    """Model comparison submenu"""
    print("\n📊 MODEL COMPARISON OPTIONS:")
    print("=" * 40)
    print("1. Quick test all models")
    print("2. Detailed accuracy comparison")
    print("3. Performance benchmark")
    print("4. Cost analysis")
    print("5. Back to main menu")

    choice = input("\nSelect option (1-5): ").strip()

    if choice == "1":
        from scripts.model_comparison.quick_test import run_quick_test_sync

        run_quick_test_sync()
    elif choice == "2":
        from scripts.model_comparison.accuracy_comparison import run_accuracy_test

        run_accuracy_test()
    elif choice == "3":
        from scripts.model_comparison.performance_benchmark import run_benchmark_sync

        run_benchmark_sync()
    elif choice == "4":
        from scripts.model_comparison.cost_analysis import run_cost_analysis

        run_cost_analysis()
    elif choice == "5":
        return
    else:
        print("❌ Invalid choice")


def fine_tuning_menu():
    """Fine-tuning submenu"""
    print("\n🎯 FINE-TUNING OPTIONS:")
    print("=" * 40)
    print("1. Prepare training data")
    print("2. Start fine-tuning job")
    print("3. Monitor training progress")
    print("4. Evaluate fine-tuned model")
    print("5. Compare fine-tuned vs base models")
    print("6. Back to main menu")

    choice = input("\nSelect option (1-6): ").strip()

    if choice == "1":
        from scripts.fine_tuning.data_preparation import prepare_data

        prepare_data()
    elif choice == "2":
        from scripts.fine_tuning.training_runner import start_training

        start_training()
    elif choice == "3":
        from scripts.fine_tuning.training_runner import monitor_training

        monitor_training()
    elif choice == "4":
        from scripts.fine_tuning.model_evaluator import evaluate_model

        evaluate_model()
    elif choice == "5":
        from scripts.fine_tuning.model_evaluator import compare_models

        compare_models()
    elif choice == "6":
        return
    else:
        print("❌ Invalid choice")


def foundry_menu():
    """Azure AI Foundry submenu"""
    print("\n🏗️  AZURE AI FOUNDRY OPTIONS:")
    print("=" * 40)
    print("1. Test Foundry connection")
    print("2. Quick capability comparison")
    print("3. Run complete evaluation")
    print("4. Generate Foundry report")
    print("5. Back to main menu")

    choice = input("\nSelect option (1-5): ").strip()

    if choice == "1":
        from scripts.foundry.connection_test import test_connection

        test_connection()
    elif choice == "2":
        from scripts.foundry.quick_comparison import run_comparison

        run_comparison()
    elif choice == "3":
        from scripts.foundry.complete_evaluation import run_evaluation

        run_evaluation()
    elif choice == "4":
        from scripts.foundry.report_generator import generate_report

        generate_report()
    elif choice == "5":
        return
    else:
        print("❌ Invalid choice")


def utilities_menu():
    """Utilities submenu"""
    print("\n🛠️  UTILITIES:")
    print("=" * 40)
    print("1. Test basic Azure OpenAI connection")
    print("2. Show current project structure")
    print("3. Clean temporary files")
    print("4. Show configuration")
    print("5. Back to main menu")

    choice = input("\nSelect option (1-5): ").strip()

    if choice == "1":
        from src.models.azure_openai_client import AzureOpenAIClient
        import asyncio

        async def test():
            try:
                client = AzureOpenAIClient()
                result = await client.single_inference(
                    "gpt-35-turbo", "Test connection"
                )
                print("✅ Connection successful!")
                print(f"   Response: {result.prediction}")
            except Exception as e:
                print(f"❌ Connection failed: {e}")

        asyncio.run(test())

    elif choice == "2":
        show_project_structure()
    elif choice == "3":
        clean_temporary_files()
    elif choice == "4":
        show_configuration()
    elif choice == "5":
        return
    else:
        print("❌ Invalid choice")


def show_project_structure():
    """Show organized project structure"""
    print("\n📁 PROJECT STRUCTURE:")
    print("=" * 40)
    print("📂 azure-experiments/")
    print("  ├── 📂 src/                    # Core source code")
    print("  │   ├── 📂 config/             # Configuration")
    print("  │   ├── 📂 data/               # Data loaders")
    print("  │   ├── 📂 models/             # Model clients")
    print("  │   └── 📂 experiments/        # Experiment code")
    print("  ├── 📂 scripts/                # Organized scripts")
    print("  │   ├── 📂 model_comparison/   # Model testing")
    print("  │   ├── 📂 fine_tuning/        # Fine-tuning tools")
    print("  │   └── 📂 foundry/            # Azure AI Foundry")
    print("  ├── 📂 data/                   # Datasets")
    print("  │   ├── 📂 archive/            # AG News CSV files")
    print("  │   └── 📂 fine_tuning/        # JSONL files")
    print("  ├── 📂 docs/                   # Documentation")
    print("  ├── 📂 results/                # Experiment results")
    print("  └── 📄 main.py                 # This file")


def clean_temporary_files():
    """Clean up temporary and duplicate files"""
    import glob

    print("\n🧹 Cleaning temporary files...")

    # Files to clean up
    temp_patterns = [
        "*.pyc",
        "__pycache__",
        "*.tmp",
        "*_temp.py",
    ]

    cleaned = 0
    for pattern in temp_patterns:
        files = glob.glob(pattern)
        for file in files:
            try:
                if os.path.isfile(file):
                    os.remove(file)
                    cleaned += 1
                elif os.path.isdir(file):
                    import shutil

                    shutil.rmtree(file)
                    cleaned += 1
            except Exception as e:
                print(f"⚠️  Could not remove {file}: {e}")

    print(f"✅ Cleaned {cleaned} temporary files")


def show_configuration():
    """Show current configuration"""
    print("\n⚙️  CURRENT CONFIGURATION:")
    print("=" * 40)

    try:
        from src.config.settings import azure_config

        print(f"✅ Azure OpenAI Endpoint: {azure_config.openai_endpoint}")
        print(
            f"✅ Azure OpenAI Key: {'*' * 20}...{azure_config.openai_key[-4:] if azure_config.openai_key else 'Not set'}"
        )

        # Check deployed models
        print(f"\n📊 Deployed Models:")
        deployed_models = ["gpt-35-turbo", "gpt-4o", "gpt-4.1-mini"]
        for model in deployed_models:
            print(f"   ✅ {model}")

    except Exception as e:
        print(f"❌ Configuration error: {e}")


def run_architecture_comparison():
    """Run comprehensive cloud vs local architecture comparison"""
    print("\n🏗️ CLOUD vs LOCAL ARCHITECTURE COMPARISON")
    print("=" * 60)
    print("This analysis will compare Azure cloud platform vs local model architecture")
    print("Focus areas: latency, throughput, scaling, cost, reliability")
    print()

    try:
        from scripts.architecture_comparison.cloud_vs_local_benchmark import (
            CloudVsLocalBenchmark,
        )

        benchmark = CloudVsLocalBenchmark()

        # Run async comparison
        import asyncio

        asyncio.run(benchmark.run_comprehensive_comparison())

    except ImportError as e:
        print(f"❌ Could not import benchmark module: {e}")
        print("Running simplified comparison...")
        run_quick_cloud_test()
    except Exception as e:
        print(f"❌ Error running architecture comparison: {e}")


def run_quick_cloud_test():
    """Run quick cloud performance test"""
    print("\n🚀 QUICK CLOUD PERFORMANCE TEST")
    print("=" * 50)
    print("Testing Azure cloud latency and basic performance metrics")
    print()

    try:
        # Import and run the standalone test logic
        import subprocess
        import sys

        # Run the standalone test
        result = subprocess.run(
            [sys.executable, "standalone_azure_test.py"],
            capture_output=True,
            text=True,
            cwd=".",
        )

        if result.returncode == 0:
            print(result.stdout)
        else:
            print("❌ Error running test:")
            print(result.stderr)

    except Exception as e:
        print(f"❌ Error running quick test: {e}")
        print("Manual test recommendation:")
        print("  1. Check Azure OpenAI connection")
        print("  2. Test single request latency")
        print("  3. Compare with local setup estimates")


def main():
    """Main application loop"""
    while True:
        try:
            show_main_menu()
            choice = input("Select option (0-16): ").strip()

            if choice == "0":
                print("\n👋 Thanks for using Azure AI Experiments!")
                break
            elif choice == "1":
                from scripts.model_comparison.quick_test import run_quick_test_sync

                run_quick_test_sync()
            elif choice == "2":
                model_comparison_menu()
            elif choice == "3":
                from scripts.model_comparison.performance_benchmark import (
                    run_benchmark_sync,
                )

                run_benchmark_sync()
            elif choice == "4":
                from scripts.model_comparison.discovery import discover_deployments_sync

                discover_deployments_sync()
            elif choice == "5":
                from scripts.fine_tuning.data_preparation import prepare_data

                prepare_data()
            elif choice == "6":
                fine_tuning_menu()
            elif choice == "7":
                from scripts.fine_tuning.model_evaluator import evaluate_model

                evaluate_model()
            elif choice == "8":
                from scripts.foundry.connection_test import test_connection

                test_connection()
            elif choice == "9":
                foundry_menu()
            elif choice == "10":
                from scripts.foundry.complete_evaluation import run_evaluation

                run_evaluation()
            elif choice == "11":
                # Cloud vs Local Architecture Analysis
                run_architecture_comparison()
            elif choice == "12":
                # Quick Cloud Performance Test
                run_quick_cloud_test()
            elif choice == "13":
                from scripts.reporting.report_generator import (
                    generate_comprehensive_report,
                )

                generate_comprehensive_report()
            elif choice == "14":
                show_results_summary()
            elif choice == "15":
                show_documentation()
            elif choice == "16":
                utilities_menu()
            elif choice == "17":
                clean_temporary_files()
            elif choice == "18":
                show_project_structure()
            else:
                print("❌ Invalid choice. Please select 0-18.")

            if choice != "0":
                input("\nPress Enter to continue...")

        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            input("Press Enter to continue...")


def show_results_summary():
    """Show experiment results summary"""
    try:
        with open("docs/EXPERIMENT_RESULTS_SUMMARY.md", "r") as f:
            content = f.read()
            # Show first 50 lines
            lines = content.split("\n")[:50]
            print("\n📊 EXPERIMENT RESULTS SUMMARY:")
            print("=" * 50)
            for line in lines:
                print(line)
            if len(content.split("\n")) > 50:
                print(
                    "\n... (truncated - see docs/EXPERIMENT_RESULTS_SUMMARY.md for full content)"
                )
    except FileNotFoundError:
        print("❌ Results summary not found. Run some experiments first!")


def show_documentation():
    """Show available documentation"""
    print("\n📚 AVAILABLE DOCUMENTATION:")
    print("=" * 40)

    docs = [
        (
            "docs/EXPERIMENT_RESULTS_SUMMARY.md",
            "Complete experiment results and findings",
        ),
        ("docs/FINE_TUNING_GUIDE.md", "Comprehensive fine-tuning guide"),
        ("docs/MODEL_DEPLOYMENT_GUIDE.md", "Model deployment recommendations"),
        ("docs/FOUNDRY_EVALUATION_GUIDE.md", "Azure AI Foundry evaluation"),
        ("docs/EVALUATION_PLAN.md", "Overall evaluation strategy"),
    ]

    for i, (file, description) in enumerate(docs, 1):
        if os.path.exists(file):
            print(f"{i}. {file}")
            print(f"   📝 {description}")
        else:
            print(f"{i}. {file} (not found)")

    print(f"\n💡 Use any text editor to view these files")


if __name__ == "__main__":
    main()
