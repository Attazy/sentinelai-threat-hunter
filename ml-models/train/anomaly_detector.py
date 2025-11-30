"""
Anomaly Detection using Machine Learning
Detects abnormal patterns in security logs
"""

import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib
import json
from datetime import datetime

class AnomalyDetector:
    def __init__(self, contamination=0.1):
        """
        Initialize anomaly detector
        
        Args:
            contamination: Expected proportion of outliers (0.1 = 10%)
        """
        self.model = IsolationForest(
            contamination=contamination,
            random_state=42,
            n_estimators=100
        )
        self.scaler = StandardScaler()
        self.is_trained = False
        
    def extract_features(self, log_data):
        """
        Extract numerical features from log data
        
        Features:
        - Hour of day
        - Day of week
        - Failed attempt count
        - Port number (if available)
        - Source IP hash
        - Message length
        """
        features = []
        
        # Time-based features
        timestamp = log_data.get('timestamp', datetime.now().isoformat())
        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        features.append(dt.hour)
        features.append(dt.weekday())
        
        # Attempt count
        features.append(log_data.get('attempts', 1))
        
        # Port number
        features.append(log_data.get('port', 0))
        
        # Source IP hash (convert to number)
        source_ip = log_data.get('source_ip', '0.0.0.0')
        ip_hash = sum(int(x) for x in source_ip.split('.') if x.isdigit())
        features.append(ip_hash)
        
        # Message length
        message = log_data.get('message', '')
        features.append(len(message))
        
        # Failed/denied keywords
        text = json.dumps(log_data).lower()
        features.append(1 if 'failed' in text else 0)
        features.append(1 if 'denied' in text else 0)
        features.append(1 if 'error' in text else 0)
        
        return np.array(features).reshape(1, -1)
    
    def train(self, log_dataset):
        """
        Train the model on historical log data
        
        Args:
            log_dataset: List of log dictionaries
        """
        if len(log_dataset) < 10:
            print("Warning: Need at least 10 samples to train")
            return False
        
        # Extract features from all logs
        X = []
        for log in log_dataset:
            features = self.extract_features(log)
            X.append(features[0])
        
        X = np.array(X)
        
        # Normalize features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model
        self.model.fit(X_scaled)
        self.is_trained = True
        
        print(f"✅ Model trained on {len(log_dataset)} samples")
        return True
    
    def predict(self, log_data):
        """
        Predict if log is anomalous
        
        Returns:
            (is_anomaly, anomaly_score)
            is_anomaly: True if anomalous
            anomaly_score: 0.0-1.0 (higher = more anomalous)
        """
        if not self.is_trained:
            # Fallback to rule-based if not trained
            return self._rule_based_detection(log_data)
        
        # Extract features
        features = self.extract_features(log_data)
        
        # Scale features
        features_scaled = self.scaler.transform(features)
        
        # Predict (-1 = anomaly, 1 = normal)
        prediction = self.model.predict(features_scaled)[0]
        
        # Get anomaly score (lower = more anomalous)
        score = self.model.score_samples(features_scaled)[0]
        
        # Convert to 0-1 scale (higher = more anomalous)
        # Typical scores range from -0.5 to 0.5
        anomaly_score = max(0, min(1, (-score + 0.5)))
        
        is_anomaly = prediction == -1
        
        return is_anomaly, anomaly_score
    
    def _rule_based_detection(self, log_data):
        """
        Fallback rule-based detection when model not trained
        """
        score = 0.0
        text = json.dumps(log_data).lower()
        
        # Check suspicious patterns
        if 'failed' in text or 'denied' in text:
            score += 0.3
        
        if log_data.get('attempts', 1) > 5:
            score += 0.4
        
        if 'admin' in text or 'root' in text:
            score += 0.2
        
        # SQL injection patterns
        if any(word in text for word in ['union', 'select', 'drop']):
            score += 0.4
        
        is_anomaly = score > 0.5
        return is_anomaly, min(score, 1.0)
    
    def save_model(self, filepath='anomaly_model.pkl'):
        """Save trained model to disk"""
        if not self.is_trained:
            print("Warning: Model not trained yet")
            return False
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'is_trained': self.is_trained
        }
        joblib.dump(model_data, filepath)
        print(f"✅ Model saved to {filepath}")
        return True
    
    def load_model(self, filepath='anomaly_model.pkl'):
        """Load trained model from disk"""
        try:
            model_data = joblib.load(filepath)
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.is_trained = model_data['is_trained']
            print(f"✅ Model loaded from {filepath}")
            return True
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            return False


# Example usage
if __name__ == "__main__":
    # Create detector
    detector = AnomalyDetector()
    
    # Sample training data (normal logs)
    training_data = [
        {"source_ip": "192.168.1.10", "port": 80, "message": "GET /index.html", "attempts": 1, "timestamp": "2024-01-01T10:00:00"},
        {"source_ip": "192.168.1.11", "port": 443, "message": "POST /api/login", "attempts": 1, "timestamp": "2024-01-01T10:05:00"},
        {"source_ip": "192.168.1.12", "port": 80, "message": "GET /about.html", "attempts": 1, "timestamp": "2024-01-01T10:10:00"},
        {"source_ip": "192.168.1.13", "port": 22, "message": "SSH login success", "attempts": 2, "timestamp": "2024-01-01T10:15:00"},
        {"source_ip": "192.168.1.14", "port": 443, "message": "GET /dashboard", "attempts": 1, "timestamp": "2024-01-01T10:20:00"},
        {"source_ip": "192.168.1.15", "port": 80, "message": "GET /contact", "attempts": 1, "timestamp": "2024-01-01T10:25:00"},
        {"source_ip": "192.168.1.16", "port": 443, "message": "POST /api/data", "attempts": 1, "timestamp": "2024-01-01T10:30:00"},
        {"source_ip": "192.168.1.17", "port": 80, "message": "GET /products", "attempts": 1, "timestamp": "2024-01-01T10:35:00"},
        {"source_ip": "192.168.1.18", "port": 22, "message": "SSH login success", "attempts": 1, "timestamp": "2024-01-01T10:40:00"},
        {"source_ip": "192.168.1.19", "port": 443, "message": "GET /profile", "attempts": 1, "timestamp": "2024-01-01T10:45:00"},
    ]
    
    # Train model
    detector.train(training_data)
    
    # Test with anomalous log
    test_log = {
        "source_ip": "103.45.67.89",
        "port": 22,
        "message": "SSH login failed for admin",
        "attempts": 15,
        "timestamp": "2024-01-01T03:00:00"
    }
    
    is_anomaly, score = detector.predict(test_log)
    print(f"\nTest Result: Anomaly={is_anomaly}, Score={score:.2f}")
