import pandas as pd
import numpy as np

def clean_data(df, remove_duplicates=True, fill_missing=True):
    """Clean dataset by removing duplicates and handling missing values"""
    df_clean = df.copy()
    
    if remove_duplicates:
        df_clean = df_clean.drop_duplicates()
    
    if fill_missing:
        # Fill numeric columns with mean
        numeric_cols = df_clean.select_dtypes(include=[np.number]).columns
        df_clean[numeric_cols] = df_clean[numeric_cols].fillna(df_clean[numeric_cols].mean())
        
        # Fill categorical columns with mode
        categorical_cols = df_clean.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            df_clean[col] = df_clean[col].fillna(df_clean[col].mode()[0] if not df_clean[col].mode().empty else 'Unknown')
    
    return df_clean

def detect_column_types(df):
    """Detect and categorize column types"""
    column_types = {
        'numeric': [],
        'categorical': [],
        'datetime': [],
        'text': []
    }
    
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            column_types['numeric'].append(col)
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            column_types['datetime'].append(col)
        elif df[col].nunique() < len(df) * 0.5:
            column_types['categorical'].append(col)
        else:
            column_types['text'].append(col)
    
    return column_types
