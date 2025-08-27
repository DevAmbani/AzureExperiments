import pandas as pd
import os
import json
from typing import Tuple, List, Dict
from ..config.settings import experiment_config

class AGNewsLoader:
    def __init__(self):
        self.processed_dir = experiment_config.processed_data_path
        
        # Create directories
        os.makedirs(self.processed_dir, exist_ok=True)
        
        # AG News categories (standard AG News format)
        self.categories = {
            1: "World",
            2: "Sports", 
            3: "Business",
            4: "Science/Technology"
        }
        
        # Some datasets use 0-based indexing
        self.categories_alt = {
            0: "World",
            1: "Sports", 
            2: "Business",
            3: "Science/Technology"
        }
    
    def load_existing_data(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Load data from your existing archive files"""
        print("Loading AG News dataset from archive...")
        
        try:
            # Load train and test data
            train_df = pd.read_csv(experiment_config.train_data_path)
            test_df = pd.read_csv(experiment_config.test_data_path)
            
            print(f"Loaded {len(train_df)} training samples and {len(test_df)} test samples")
            print(f"Train columns: {list(train_df.columns)}")
            print(f"Test columns: {list(test_df.columns)}")
            
            # Handle different possible column formats
            train_df, test_df = self._standardize_format(train_df, test_df)
            
            return train_df, test_df
            
        except FileNotFoundError as e:
            print(f"❌ Could not find data files: {e}")
            print("Please make sure archive/train.csv and archive/test.csv exist")
            raise
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            raise
    
    def _standardize_format(self, train_df: pd.DataFrame, test_df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Standardize the data format regardless of original column names"""
        
        def standardize_df(df: pd.DataFrame) -> pd.DataFrame:
            df = df.copy()
            
            # Handle different possible column formats
            if 'Class Index' in df.columns:
                df['label'] = df['Class Index']
            elif 'class' in df.columns:
                df['label'] = df['class']
            elif 'target' in df.columns:
                df['label'] = df['target']
            
            if 'Description' in df.columns:
                df['text'] = df['Description']
            elif 'description' in df.columns:
                df['text'] = df['description']
            elif 'content' in df.columns:
                df['text'] = df['content']
            
            # Add title to text if available
            if 'Title' in df.columns and 'text' in df.columns:
                df['text'] = df['Title'].astype(str) + " " + df['text'].astype(str)
            elif 'title' in df.columns and 'text' in df.columns:
                df['text'] = df['title'].astype(str) + " " + df['text'].astype(str)
            
            # Map labels to category names
            if df['label'].min() == 0:  # 0-based indexing
                df['category_name'] = df['label'].map(self.categories_alt)
            else:  # 1-based indexing
                df['category_name'] = df['label'].map(self.categories)
            
            # Keep only the columns we need
            return df[['text', 'label', 'category_name']].dropna()
        
        train_standardized = standardize_df(train_df)
        test_standardized = standardize_df(test_df)
        
        print(f"Standardized format:")
        print(f"  Train shape: {train_standardized.shape}")
        print(f"  Test shape: {test_standardized.shape}")
        print(f"  Categories: {test_standardized['category_name'].value_counts().to_dict()}")
        
        return train_standardized, test_standardized
    
    def create_experiment_samples(self, test_df: pd.DataFrame, 
                                sizes: List[int] = None) -> Dict[str, pd.DataFrame]:
        """Create different sized samples for experiments"""
        if sizes is None:
            sizes = experiment_config.test_sizes
        
        samples = {}
        
        for size in sizes:
            print(f"Creating sample of size {size}...")
            
            # Stratified sampling to maintain class balance
            sample_dfs = []
            samples_per_class = size // len(self.categories)
            
            for category in test_df['category_name'].unique():
                category_df = test_df[test_df['category_name'] == category]
                sample_size = min(len(category_df), samples_per_class)
                category_sample = category_df.sample(n=sample_size, random_state=42)
                sample_dfs.append(category_sample)
            
            sample_df = pd.concat(sample_dfs, ignore_index=True)
            
            # If we need more samples, add randomly
            if len(sample_df) < size:
                remaining_needed = size - len(sample_df)
                remaining_df = test_df.drop(sample_df.index)
                if len(remaining_df) > 0:
                    additional_sample = remaining_df.sample(
                        n=min(remaining_needed, len(remaining_df)), 
                        random_state=42
                    )
                    sample_df = pd.concat([sample_df, additional_sample], ignore_index=True)
            
            # Shuffle the final sample
            sample_df = sample_df.sample(frac=1, random_state=42).reset_index(drop=True)
            
            samples[f"sample_{size}"] = sample_df
            
            # Save to file
            sample_path = os.path.join(self.processed_dir, f"test_sample_{size}.csv")
            sample_df.to_csv(sample_path, index=False)
            
            print(f"  Saved {len(sample_df)} samples to {sample_path}")
            print(f"  Category distribution: {sample_df['category_name'].value_counts().to_dict()}")
        
        return samples
    
    def get_sample_texts_and_labels(self, size: int) -> Tuple[List[str], List[str]]:
        """Get sample texts and labels for experiments"""
        sample_path = os.path.join(self.processed_dir, f"test_sample_{size}.csv")
        
        if not os.path.exists(sample_path):
            print(f"Sample file {sample_path} doesn't exist. Creating it...")
            _, test_df = self.load_existing_data()
            samples = self.create_experiment_samples(test_df, [size])
            sample_df = samples[f"sample_{size}"]
        else:
            sample_df = pd.read_csv(sample_path)
        
        return sample_df['text'].tolist(), sample_df['category_name'].tolist()