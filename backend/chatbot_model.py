import tensorflow as tf
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import Dense, Dropout
from tensorflow.keras.optimizers import Adam
import numpy as np
import pickle
import os
from utils import load_intents, clean_text

class ITChatbotModel:
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.label_encoder = None
        self.intents = None
        
    def create_model(self, input_shape, output_shape):
        """Create neural network model"""
        model = Sequential([
            Dense(128, input_shape=(input_shape,), activation='relu'),
            Dropout(0.5),
            Dense(64, activation='relu'),
            Dropout(0.5),
            Dense(output_shape, activation='softmax')
        ])
        
        model.compile(
            loss='categorical_crossentropy',
            optimizer=Adam(learning_rate=0.001),
            metrics=['accuracy']
        )
        
        return model
    
    def train(self, X_train, y_train, epochs=200):
        """Train the model"""
        self.model.fit(X_train, y_train, epochs=epochs, batch_size=5, verbose=1)
    
    def predict(self, text):
        """Predict intent for given text"""
        try:
            if not self.model:
                raise Exception("Model not trained or loaded")
            
            # Preprocess input
            tokens = clean_text(text)
            vocab = self.tokenizer
            
            # Create bag of words
            bag = [0] * len(vocab)
            for w in tokens:
                for i, word in enumerate(vocab):
                    if word == w:
                        bag[i] = 1
            
            # Predict
            results = self.model.predict(np.array([bag]), verbose=0)[0]
            threshold = 0.25
            results = [[i, r] for i, r in enumerate(results) if r > threshold]
            results.sort(key=lambda x: x[1], reverse=True)
            
            return_list = []
            for r in results:
                return_list.append({
                    "intent": self.label_encoder.classes_[r[0]],
                    "probability": str(r[1])
                })
            
            return return_list
        except Exception as e:
            print(f"Prediction error: {e}")
            return []
    
    def get_response(self, intent_tag):
        """Get random response for intent"""
        if self.intents:
            for intent in self.intents['intents']:
                if intent['tag'] == intent_tag:
                    return np.random.choice(intent['responses'])
        
        # Fallback responses
        fallback_responses = [
            "I'm here to help with IT issues. Could you tell me more about the problem?",
            "For immediate assistance, please contact IT support at ext. 5555.",
            "Let me help you with that. What specific issue are you facing?",
            "I understand. Please provide more details about your IT concern."
        ]
        return np.random.choice(fallback_responses)
    
    def save_model(self, model_path='model/chatbot_model.h5', 
                   tokenizer_path='model/tokenizer.pkl', 
                   encoder_path='model/label_encoder.pkl'):
        """Save model and preprocessing objects"""
        # Create directory if it doesn't exist
        os.makedirs('model', exist_ok=True)
        
        self.model.save(model_path)
        with open(tokenizer_path, 'wb') as f:
            pickle.dump(self.tokenizer, f)
        with open(encoder_path, 'wb') as f:
            pickle.dump(self.label_encoder, f)
    
    def load_model(self, model_path='model/chatbot_model.h5', 
                   tokenizer_path='model/tokenizer.pkl', 
                   encoder_path='model/label_encoder.pkl'):
        """Load saved model"""
        try:
            self.model = load_model(model_path)
            with open(tokenizer_path, 'rb') as f:
                self.tokenizer = pickle.load(f)
            with open(encoder_path, 'rb') as f:
                self.label_encoder = pickle.load(f)
            self.intents = load_intents()
            print("[SUCCESS] Model loaded successfully!")
        except Exception as e:
            print(f"[WARNING] Could not load trained model: {e}")
            print("Creating fallback model...")
            self.create_fallback_model()
    
    def create_fallback_model(self):
        """Create a simple fallback model"""
        # Simple rule-based responses
        self.intents = {
            'intents': [
                {
                    'tag': 'greeting',
                    'patterns': [],
                    'responses': ['Hello! I am your IT assistant. How can I help you today?']
                },
                {
                    'tag': 'fallback',
                    'patterns': [],
                    'responses': [
                        'I understand. Please contact IT support at extension 5555.',
                        'For immediate help, email helpdesk@company.com.',
                        'Please provide more details about your IT issue.'
                    ]
                }
            ]
        }
        print("[SUCCESS] Fallback model activated")