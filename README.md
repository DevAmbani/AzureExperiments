# 🚀 Azure AI Experiments Suite

A comprehensive toolkit for comparing **Azure Cloud AI platform performance vs Local model architecture**, including fine-tuning capabilities and Azure AI Foundry evaluation.

## 🎯 Quick Start

```bash
# Run the main application
python main.py
```

This provides an interactive menu for all experiments and tools.

## 📊 Key Results Summary

Architecture comparison findings:

| Architecture    | Latency | Throughput | Scaling          | Key Characteristics  |
| --------------- | ------- | ---------- | ---------------- | -------------------- |
| **Azure Cloud** | ~300ms  | Unlimited  | Auto-scaling     | Pay-per-use model    |
| **Local Setup** | ~45ms   | 22 req/sec | Hardware limited | Fixed infrastructure |

**Key Insight**: Local wins on latency (6.7x faster), Cloud wins on scaling and maintenance!

**Decision factors**: Request volume, latency requirements, scaling needs, and operational preferences.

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
│   ├── 📂 foundry/               # Azure AI Foundry
│   └── 📂 architecture_comparison/ # Cloud vs Local analysis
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

### �️ Architecture Comparison

- **Cloud vs Local Analysis** - Comprehensive comparison framework
- **Quick Performance Tests** - Fast Azure cloud latency testing
- **Performance Analysis** - Latency and throughput optimization
- **Scaling Evaluation** - Auto-scaling vs hardware limitations

### �🎯 Fine-Tuning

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

# Cloud vs Local architecture comparison
python scripts/architecture_comparison/quick_comparison.py

# Comprehensive cloud vs local analysis
python scripts/architecture_comparison/cloud_vs_local_benchmark.py
```

## 📚 Documentation

All guides and results are in the `docs/` folder:

- **EXPERIMENT_RESULTS_SUMMARY.md** - Complete findings
- **FINE_TUNING_GUIDE.md** - Fine-tuning walkthrough
- **MODEL_DEPLOYMENT_GUIDE.md** - Deployment recommendations
- **EVALUATION_PLAN.md** - Testing strategy

## 🏆 Key Findings

1. **Architecture Decision**: Local setup wins on latency (6.7x faster), Azure wins on scaling and maintenance
2. **Performance Trade-offs**: Speed vs scalability - key decision factor for your workload
3. **Fine-tuning potential** - 5-8% accuracy improvement for $6
4. **Azure AI Foundry** - Better for complex ML workflows
5. **Model switching** - Instant switching between deployments

## 🚀 Getting Started

1. **Run interactive menu**: `python main.py`
2. **Choose option 1**: Quick model test
3. **See your results**: Compare all deployed models
4. **Try fine-tuning**: Option 5 to prepare data, Option 6 to train

## 🏛️ Architecture Comparison

**New! Cloud vs Local Analysis:**

1. **Quick test**: `python main.py` → Option 12 (Quick Cloud Performance Test)
2. **Full analysis**: `python main.py` → Option 11 (Cloud vs Local Architecture Analysis)
3. **View results**: Check `results/` folder for detailed JSON reports

**Key Questions Answered:**

- Which is faster: Azure cloud or local inference?
- How do they compare on scaling and reliability?
- What are the trade-offs between approaches?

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

## 🎯 Architecture Decision Framework

**Choose Azure Cloud when:**

- Variable/unpredictable workloads (auto-scaling)
- Zero maintenance preferred
- Global availability needed
- Getting started quickly

**Choose Local Setup when:**

- Low latency critical (<100ms)
- High request volumes
- Data privacy requirements
- Technical expertise available

**Hybrid Approach:**

- Local for high-volume/low-latency
- Cloud for overflow and spikes
- Best of both worlds
