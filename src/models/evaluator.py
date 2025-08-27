from typing import List, Dict, Any
import pandas as pd
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix
import numpy as np

class ModelEvaluator:
    def __init__(self):
        self.categories = ["World", "Sports", "Business", "Science/Technology"]
    
    def evaluate_predictions(self, true_labels: List[str], predictions: List[str]) -> Dict[str, Any]:
        """Evaluate model predictions against true labels"""
        
        # Clean predictions - handle cases where model didn't follow format
        cleaned_predictions = []
        for pred in predictions:
            pred_clean = self.clean_prediction(pred)
            cleaned_predictions.append(pred_clean)
        
        # Calculate metrics
        accuracy = accuracy_score(true_labels, cleaned_predictions)
        precision, recall, f1, support = precision_recall_fscore_support(
            true_labels, cleaned_predictions, average='weighted', zero_division=0
        )
        
        # Per-class metrics
        per_class_precision, per_class_recall, per_class_f1, per_class_support = precision_recall_fscore_support(
            true_labels, cleaned_predictions, average=None, zero_division=0, labels=self.categories
        )
        
        # Confusion matrix
        cm = confusion_matrix(true_labels, cleaned_predictions, labels=self.categories)
        
        return {
            "accuracy": accuracy,
            "weighted_precision": precision,
            "weighted_recall": recall,
            "weighted_f1": f1,
            "per_class_metrics": {
                category: {
                    "precision": per_class_precision[i],
                    "recall": per_class_recall[i],
                    "f1": per_class_f1[i],
                    "support": int(per_class_support[i])
                }
                for i, category in enumerate(self.categories)
            },
            "confusion_matrix": cm.tolist(),
            "total_samples": len(true_labels),
            "correct_predictions": int(np.sum(np.array(true_labels) == np.array(cleaned_predictions)))
        }
    
    def clean_prediction(self, prediction: str) -> str:
        """Clean model prediction to match expected categories"""
        if not prediction or prediction == "Error":
            return "World"  # Default fallback
        
        pred_lower = prediction.lower().strip()
        
        # Direct matches
        if "world" in pred_lower or "international" in pred_lower or "politics" in pred_lower:
            return "World"
        elif "sports" in pred_lower or "sport" in pred_lower:
            return "Sports"
        elif "business" in pred_lower or "financial" in pred_lower or "economic" in pred_lower:
            return "Business"
        elif "science" in pred_lower or "technology" in pred_lower or "tech" in pred_lower:
            return "Science/Technology"
        else:
            # If no match found, return the original (might be correct)
            for category in self.categories:
                if category.lower() in pred_lower:
                    return category
            
            # Final fallback
            return "World"
    
    def create_results_summary(self, results: Dict[str, Any]) -> str:
        """Create a readable summary of results"""
        summary = f"""
Classification Results Summary:
==============================
Overall Accuracy: {results['accuracy']:.3f} ({results['correct_predictions']}/{results['total_samples']})
Weighted F1-Score: {results['weighted_f1']:.3f}
Weighted Precision: {results['weighted_precision']:.3f}
Weighted Recall: {results['weighted_recall']:.3f}

Per-Class Performance:
"""
        
        for category, metrics in results['per_class_metrics'].items():
            summary += f"""
{category}:
  - Precision: {metrics['precision']:.3f}
  - Recall: {metrics['recall']:.3f}
  - F1-Score: {metrics['f1']:.3f}
  - Support: {metrics['support']} samples
"""
        
        return summary