from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, mean_squared_error
import pandas as pd

class AutoMLPipeline:
    """Automated machine learning pipeline"""
    
    def __init__(self):
        self.model = None
        self.model_type = None
    
    def train(self, X, y, task_type='classification'):
        """Train model automatically"""
        self.model_type = task_type
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Select model
        if task_type == 'classification':
            self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        else:
            self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        
        # Train
        self.model.fit(X_train, y_train)
        
        # Evaluate
        predictions = self.model.predict(X_test)
        
        if task_type == 'classification':
            score = accuracy_score(y_test, predictions)
            metric = "Accuracy"
        else:
            score = mean_squared_error(y_test, predictions)
            metric = "MSE"
        
        return {
            "model": self.model,
            "score": score,
            "metric": metric
        }
    
    def predict(self, X):
        """Make predictions"""
        if self.model is None:
            raise ValueError("Model not trained yet")
        
        return self.model.predict(X)
