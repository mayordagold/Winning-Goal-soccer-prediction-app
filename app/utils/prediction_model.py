import pandas as pd
import numpy as np
import joblib
from sklearn.pipeline import Pipeline
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import os

class SoccerPredictionModel:
    def __init__(self, model_path):
        self.model_path = model_path
        self.model = None
        self.features = None
        
    def load_data(self, data_path):
        """Load and preprocess data"""
        df = pd.read_csv(data_path)
        
        # Preprocessing steps would go here
        # Feature engineering, cleaning, etc.
        
        return df
        
    def train(self, data_path):
        """Train the model"""
        df = self.load_data(data_path)
        
        # Define features and target
        # This would be customized based on your actual data
        self.features = ['home_form', 'away_form', 'h2h_goals_avg_home', 
                        'h2h_goals_avg_away', 'home_xg', 'away_xg']
        X = df[self.features]
        y = df['result']  # This would need to be encoded
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Create and train model
        self.model = XGBClassifier(
            n_estimators=100,
            max_depth=4,
            learning_rate=0.1,
            random_state=42
        )
        
        self.model.fit(X_train, y_train)
        
        # Evaluate model
        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        print(f"Model accuracy: {accuracy:.2f}")
        
        # Save model
        self.save_model()
        
        return accuracy
        
    def predict(self, match_data):
        """Make predictions for new matches"""
        if self.model is None:
            self.load_model()
            
        # Prepare features for prediction
        features_df = pd.DataFrame([match_data])
        
        # Ensure all required features are present
        for feature in self.features:
            if feature not in features_df.columns:
                features_df[feature] = 0  # Default value
                
        # Make prediction
        prediction = self.model.predict_proba(features_df[self.features])
        
        return prediction
        
    def save_model(self):
        """Save model to disk"""
        joblib.dump({
            'model': self.model,
            'features': self.features
        }, self.model_path)
        
    def load_model(self):
        """Load model from disk"""
        if os.path.exists(self.model_path):
            saved_data = joblib.load(self.model_path)
            self.model = saved_data['model']
            self.features = saved_data['features']
        else:
            raise FileNotFoundError("Model not found. Train the model first.")