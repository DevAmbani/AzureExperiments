# 🎯 Fine-Tuning Strategy for AG News Classification

## 📊 **Current Baseline Performance**

- **GPT-3.5-Turbo**: 85% accuracy, $0.000143/request
- **GPT-4.1-Mini**: Expected 87-90% accuracy, $0.000016/request
- **GPT-4o**: Expected 92-95% accuracy, $0.000520/request

## 🚀 **Fine-Tuning Potential**

### **Why Fine-Tune?**

✅ **Improve accuracy** from 85-95% to potentially 95-98%
✅ **Reduce inference costs** with smaller, specialized models
✅ **Faster responses** with optimized model behavior
✅ **Custom classification categories** if needed
✅ **Consistent output format** (no prompt engineering needed)

### **Expected Improvements:**

- **Accuracy**: +3-8% improvement over base models
- **Consistency**: More reliable classification decisions
- **Speed**: 10-20% faster inference (less prompt processing)
- **Cost**: Potentially cheaper with smaller fine-tuned models

## 📋 **Fine-Tuning Options for Your Models**

### **1. GPT-3.5-Turbo Fine-Tuning** ⭐ **RECOMMENDED**

**Why Best Choice:**

- ✅ **Proven performance** (your current 85% baseline)
- ✅ **Reasonable cost** ($0.008 per 1K training tokens)
- ✅ **Fast training** (typically 10-30 minutes)
- ✅ **Well-documented** process

**Training Cost Estimate:**

- **Preparation**: ~1,000 samples × 150 tokens = 150K tokens
- **Training Cost**: 150K × $0.008/1K = **$1.20 per training run**
- **Inference Cost**: Same as base model ($0.0015/$0.002 per 1K tokens)

### **2. GPT-4.1-Mini Fine-Tuning** 🆕 **EXPERIMENTAL**

**Potential Benefits:**

- ✅ **Lowest inference cost** (89% cheaper than baseline)
- ✅ **Latest model architecture**
- ⚠️ **Unknown fine-tuning availability** (check Azure portal)

### **3. GPT-4o Fine-Tuning** 💰 **PREMIUM**

**When to Use:**

- ✅ **Highest accuracy target** (98%+ goal)
- ✅ **Complex classification** needs
- ❌ **Expensive training** (~$0.025 per 1K tokens)

## 🛠️ **Implementation Strategy**

### **Phase 1: Data Preparation** (Your AG News Dataset)

**Current Dataset:**

- ✅ **120,001 training samples** - Excellent size for fine-tuning
- ✅ **7,601 test samples** - Good for validation
- ✅ **4 categories**: World, Sports, Business, Science/Technology
- ✅ **Clean format**: CSV with Class Index, Title, Description

**Fine-Tuning Format Required:**

```json
{
  "messages": [
    {
      "role": "system",
      "content": "Classify news articles into: World, Sports, Business, or Science/Technology"
    },
    {
      "role": "user",
      "content": "Apple announces new iPhone with advanced AI capabilities..."
    },
    { "role": "assistant", "content": "Science/Technology" }
  ]
}
```

### **Phase 2: Training Configuration**

**Recommended Settings:**

```python
# Fine-tuning hyperparameters
{
    "model": "gpt-35-turbo",  # Your proven baseline
    "training_file": "ag_news_fine_tune.jsonl",
    "validation_file": "ag_news_validation.jsonl",
    "n_epochs": 3,  # Start with 3, adjust based on results
    "batch_size": 1,  # Azure OpenAI default
    "learning_rate_multiplier": 0.1,  # Conservative start
    "suffix": "ag-news-classifier-v1"
}
```

### **Phase 3: Training Process**

**Steps:**

1. **Convert your CSV to JSONL format**
2. **Upload training data** to Azure OpenAI
3. **Start fine-tuning job** (10-30 minutes)
4. **Monitor training metrics**
5. **Deploy fine-tuned model**
6. **Compare performance** vs base model

## 📈 **Expected Results Analysis**

### **Training Data Recommendations:**

| Dataset Size            | Expected Accuracy | Training Cost | Recommendation      |
| ----------------------- | ----------------- | ------------- | ------------------- |
| **1,000 samples**       | 87-90%            | $1.20         | Quick test          |
| **5,000 samples**       | 90-93%            | $6.00         | Good balance        |
| **25,000 samples**      | 93-96%            | $30.00        | High accuracy       |
| **Full dataset (120K)** | 95-98%            | $144.00       | Maximum performance |

### **ROI Analysis:**

**Scenario: 5,000 sample fine-tuning**

- **Training Cost**: $6.00 (one-time)
- **Expected Accuracy**: 90-93% (vs 85% baseline)
- **Improved Results**: 5-8% fewer classification errors
- **Business Value**: Higher quality automated categorization

## 🔧 **Implementation Code**

Let me create the fine-tuning implementation for your setup:

### **Data Preparation Script:**

```python
# convert_ag_news_for_finetuning.py
import pandas as pd
import json
import random

def prepare_finetuning_data():
    # Load your AG News data
    train_df = pd.read_csv('archive/train.csv')

    # Category mapping
    categories = {
        1: "World",
        2: "Sports",
        3: "Business",
        4: "Science/Technology"
    }

    # Create JSONL format
    training_data = []

    for _, row in train_df.iterrows():
        # Combine title and description
        content = f"{row['Title']} {row['Description']}"
        category = categories[row['Class Index']]

        entry = {
            "messages": [
                {
                    "role": "system",
                    "content": "Classify news articles into: World, Sports, Business, or Science/Technology"
                },
                {
                    "role": "user",
                    "content": content
                },
                {
                    "role": "assistant",
                    "content": category
                }
            ]
        }
        training_data.append(entry)

    # Sample for cost control (adjust size as needed)
    sample_size = 5000  # Start with 5K samples
    sampled_data = random.sample(training_data, sample_size)

    # Save as JSONL
    with open('ag_news_fine_tune.jsonl', 'w') as f:
        for entry in sampled_data:
            f.write(json.dumps(entry) + '\n')

    print(f"Created fine-tuning dataset with {len(sampled_data)} samples")
```

### **Fine-Tuning Script:**

```python
# run_fine_tuning.py
import openai
from openai import AzureOpenAI
import time

async def start_fine_tuning():
    client = AzureOpenAI(
        api_key=azure_config.openai_key,
        api_version="2024-02-15-preview",
        azure_endpoint=azure_config.openai_endpoint,
    )

    # Upload training file
    print("Uploading training data...")
    training_file = client.files.create(
        file=open("ag_news_fine_tune.jsonl", "rb"),
        purpose="fine-tune"
    )

    # Start fine-tuning job
    print("Starting fine-tuning job...")
    fine_tune_job = client.fine_tuning.jobs.create(
        training_file=training_file.id,
        model="gpt-35-turbo",
        hyperparameters={
            "n_epochs": 3,
            "learning_rate_multiplier": 0.1
        },
        suffix="ag-news-v1"
    )

    print(f"Fine-tuning job started: {fine_tune_job.id}")

    # Monitor progress
    while True:
        job_status = client.fine_tuning.jobs.retrieve(fine_tune_job.id)
        print(f"Status: {job_status.status}")

        if job_status.status in ["succeeded", "failed", "cancelled"]:
            break

        time.sleep(30)  # Check every 30 seconds

    if job_status.status == "succeeded":
        print(f"Fine-tuned model ready: {job_status.fine_tuned_model}")
        return job_status.fine_tuned_model
    else:
        print(f"Fine-tuning failed: {job_status.error}")
        return None
```

## 🎯 **Recommendation for Your Case**

### **Start with GPT-3.5-Turbo Fine-Tuning:**

1. **Use 5,000 samples** from your training data ($6 cost)
2. **Target 90-93% accuracy** (5-8% improvement)
3. **Deploy as new model** alongside existing models
4. **A/B test** against your current 85% baseline

### **Success Metrics:**

- ✅ **Accuracy > 90%** (5% improvement)
- ✅ **Consistent classification** (less variance)
- ✅ **Faster inference** (10-20% speed up)
- ✅ **ROI positive** within 1 month of usage

### **Next Steps:**

1. **Prepare training data** (5K samples)
2. **Run fine-tuning** ($6 investment)
3. **Deploy and test** new model
4. **Compare vs your current champions** (GPT-4.1-Mini)

**Would you like me to create the data preparation and fine-tuning scripts for your AG News dataset?**
