from sklearn.ensemble import RandomForestRegressor, IsolationForest
from sklearn.model_selection import train_test_split
import pandas as pd
import numpy as np

def forecast(df, target_column):
    """ML agent - performs forecasting"""
    try:
        # Prepare data
        X = df.select_dtypes(include=[np.number]).drop(columns=[target_column])
        y = df[target_column]
        
        # Train model
        model = RandomForestRegressor(n_estimators=100, random_state=42)
        model.fit(X, y)
        
        # Make predictions
        predictions = model.predict(X)
        
        return predictions
    
    except Exception as e:
        return f"Error in forecasting: {str(e)}"

def detect_anomalies(df):
    """Detect anomalies in dataset"""
    try:
        # Select numeric columns
        numeric_df = df.select_dtypes(include=[np.number])
        
        # Train isolation forest
        model = IsolationForest(contamination=0.1, random_state=42)
        anomalies = model.fit_predict(numeric_df)
        
        # Add anomaly column
        df_with_anomalies = df.copy()
        df_with_anomalies['anomaly'] = anomalies
        df_with_anomalies['is_anomaly'] = df_with_anomalies['anomaly'] == -1
        
        return df_with_anomalies
    
    except Exception as e:
        return f"Error detecting anomalies: {str(e)}"
