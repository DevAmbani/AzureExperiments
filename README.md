# 🚀 Azure AI Experiments Suite

A comprehensive toolkit for testing and comparing Azure OpenAI models, fine-tuning, and Azure AI Foundry evaluation.

## 🎯 Quick Start

```bash
# Run the main application
python main.py
```

This provides an interactive menu for all experiments and tools.

## 📊 Key Results Summary

Your deployed models performance:

| Model             | Cost/Request | Latency | Performance                    |
| ----------------- | ------------ | ------- | ------------------------------ |
| **GPT-4.1-Mini**  | $0.000016    | 0.308s  | 🏆 **89% cheaper, 53% faster** |
| **GPT-4o**        | $0.000520    | 0.253s  | 🔥 Premium quality, fastest    |
| **GPT-3.5-Turbo** | $0.000143    | 0.658s  | 📈 Baseline (85% accuracy)     |

**Winner: GPT-4.1-Mini** - Massive cost savings with better performance!

## 📁 Project Structure

```
azure-experiments/
├── 📄 main.py                    # Main interactive application
├── 📄 cleanup.py                 # Project organization tool
├── 📄 test_connection.py         # Basic connection test
├── 📄 requirements.txt           # Dependencies
│
├── 📂 src/                       # Core source code
│   ├── 📂 config/                # Configuration
│   ├── 📂 data/                  # Data loaders
│   ├── 📂 models/                # Model clients
│   └── 📂 experiments/           # Experiment code
│
├── 📂 scripts/                   # Organized tools
│   ├── 📂 model_comparison/      # Model testing
│   ├── 📂 fine_tuning/           # Fine-tuning tools
│   └── 📂 foundry/               # Azure AI Foundry
│
├── 📂 data/                      # Datasets
│   ├── 📂 archive/               # AG News CSV files
│   └── 📂 fine_tuning/           # JSONL training data
│
├── 📂 docs/                      # Documentation
├── 📂 results/                   # Experiment outputs
└── 📂 azexp/                     # Virtual environment
```

## 🎯 Available Features

### 📊 Model Comparison

- Quick test all deployed models
- Comprehensive accuracy comparison
- Performance benchmarking
- Cost analysis

### 🎯 Fine-Tuning

- Prepare AG News data for training
- Run fine-tuning jobs
- Evaluate fine-tuned models
- Compare with base models

### 🏗️ Azure AI Foundry

- Test Foundry capabilities
- Compare with Azure OpenAI
- Pipeline evaluation

## 📈 Quick Commands

```bash
# Interactive main menu
python main.py

# Clean up project structure
python cleanup.py

# Test basic connection
python test_connection.py

# Quick model test
python scripts/model_comparison/quick_test.py

# Performance benchmark
python scripts/model_comparison/performance_benchmark.py
```

## 📚 Documentation

All guides and results are in the `docs/` folder:

- **EXPERIMENT_RESULTS_SUMMARY.md** - Complete findings
- **FINE_TUNING_GUIDE.md** - Fine-tuning walkthrough
- **MODEL_DEPLOYMENT_GUIDE.md** - Deployment recommendations
- **EVALUATION_PLAN.md** - Testing strategy

## 🏆 Key Findings

1. **GPT-4.1-Mini is the winner** - 89% cost reduction, 53% faster
2. **Fine-tuning potential** - 5-8% accuracy improvement for $6
3. **Azure AI Foundry** - Better for complex ML workflows
4. **Model switching** - Instant switching between deployments

## 🚀 Getting Started

1. **Run interactive menu**: `python main.py`
2. **Choose option 1**: Quick model test
3. **See your results**: Compare all deployed models
4. **Try fine-tuning**: Option 5 to prepare data, Option 6 to train

## 📊 Dataset Setup

**The AG News dataset is required for fine-tuning experiments:**

1. Download AG News CSV files:
   - `train.csv` (~120K samples)
   - `test.csv` (~7.6K samples)

2. Place them in the `archive/` directory:
   ```bash
   archive/
   ├── train.csv
   └── test.csv
   ```

3. Run data preparation:
   ```bash
   python main.py
   # Select option 5: Prepare fine-tuning data
   ```

**Dataset Sources:**
- [AG News CSV on GitHub](https://github.com/mhjabreel/CharCNN_Keras/tree/master/data/ag_news_csv)
- Original: [AG's News Topic Classification Dataset](http://groups.di.unipi.it/~gulli/AG_corpus_of_news_articles.html)

**Your models are ready for production use!** 🎉
