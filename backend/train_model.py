# capstone/backend/train_model.py

import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import LabelEncoder
import pickle
import numpy as np
import os

print("--- Starting Custom Model Training ---")

DATASET_FILE = 'dataset.csv'

# 1. LOAD DATASET FROM CSV
try:
    if not os.path.exists(DATASET_FILE):
        raise FileNotFoundError(f"Error: {DATASET_FILE} not found. Please create this file in the backend directory.")
        
    # Load the CSV file. It expects the columns 'value', 'bonus', and 'rarity'.
    df = pd.read_csv(DATASET_FILE)

    if 'value' not in df.columns or 'bonus' not in df.columns or 'rarity' not in df.columns:
        raise ValueError("Error: CSV must contain 'value', 'bonus', and 'rarity' columns.")
        
    if df.empty:
        raise ValueError("Error: CSV file is empty. Cannot train model.")

except Exception as e:
    print(e)
    # Exit gracefully if data loading fails
    exit(1)

print(f"Dataset loaded successfully with {len(df)} records.")

# 2. PREPROCESSING
le = LabelEncoder()
# Fit and transform the target variable (rarity)
df['rarity_encoded'] = le.fit_transform(df['rarity'])

# Define features (X) and target (y)
X = df[['value', 'bonus']]
y = df['rarity_encoded']

# 3. TRAIN THE MODEL (The "training" step)
model = DecisionTreeClassifier(max_depth=4, random_state=42)
model.fit(X, y)

# 4. SAVE THE MODEL AND LABEL ENCODER
with open('asset_difficulty_model.pkl', 'wb') as f:
    pickle.dump(model, f)
with open('rarity_label_encoder.pkl', 'wb') as f:
    pickle.dump(le, f)

print("--- Custom Model Training Complete. Files saved: asset_difficulty_model.pkl and rarity_label_encoder.pkl ---")