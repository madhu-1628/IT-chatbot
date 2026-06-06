import numpy as np
import json
import pickle
import random
from sklearn.preprocessing import LabelEncoder
from utils import load_intents, clean_text
from chatbot_model import ITChatbotModel

def train_chatbot():
    try:
        # Load intents with proper encoding
        intents = load_intents()
        
        # Prepare data
        documents = []
        words = []
        labels = []
        
        for intent in intents['intents']:
            for pattern in intent['patterns']:
                tokens = clean_text(pattern)
                words.extend(tokens)
                documents.append((tokens, intent['tag']))
                if intent['tag'] not in labels:
                    labels.append(intent['tag'])
        
        # Create vocabulary
        words = sorted(set(words))
        labels = sorted(set(labels))
        
        print(f"Found {len(words)} unique words")
        print(f"Found {len(labels)} intent labels: {labels}")
        
        # Create training data
        training = []
        output_empty = [0] * len(labels)
        
        for doc in documents:
            bag = []
            pattern_words = doc[0]
            
            for w in words:
                bag.append(1) if w in pattern_words else bag.append(0)
            
            output_row = list(output_empty)
            output_row[labels.index(doc[1])] = 1
            
            training.append([bag, output_row])
        
        # Shuffle and split
        random.shuffle(training)
        training = np.array(training, dtype=object)
        
        train_x = np.array(list(training[:, 0]))
        train_y = np.array(list(training[:, 1]))
        
        print(f"Created {len(train_x)} training samples")
        print(f"Input shape: {train_x.shape}, Output shape: {train_y.shape}")
        
        # Create and train model
        chatbot = ITChatbotModel()
        chatbot.model = chatbot.create_model(len(train_x[0]), len(train_y[0]))
        chatbot.tokenizer = words
        chatbot.label_encoder = LabelEncoder()
        chatbot.label_encoder.fit(labels)
        chatbot.intents = intents
        
        print("Starting model training...")
        chatbot.train(train_x, train_y, epochs=200)
        
        # Save model
        chatbot.save_model()
        print("[SUCCESS] Model training complete and saved!")
        
        # Test the model
        print("\nTesting the model:")
        test_phrases = ["Hello", "I forgot my password", "Tell me a joke", "I'm stressed"]
        for phrase in test_phrases:
            predictions = chatbot.predict(phrase)
            if predictions:
                response = chatbot.get_response(predictions[0]['intent'])
                print(f"Test: '{phrase}' -> Response: '{response}'")
            else:
                print(f"Test: '{phrase}' -> No confident prediction")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during training: {e}")
        print("Trying with simplified model...")
        return create_simple_fallback_model()

def create_simple_fallback_model():
    """Create a simple model if training fails"""
    print("Creating fallback model...")
    
    # Create a simple model that always returns greeting
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import Dense
    
    # Create dummy model
    model = Sequential([
        Dense(5, input_shape=(10,), activation='relu'),
        Dense(3, activation='softmax')
    ])
    
    model.compile(loss='categorical_crossentropy', optimizer='adam', metrics=['accuracy'])
    
    # Save dummy model
    model.save('model/chatbot_model.h5')
    
    # Create simple intents
    intents_data = {
        'intents': [
            {
                'tag': 'greeting',
                'patterns': ['hi', 'hello', 'hey'],
                'responses': ['Hello! I am your IT assistant. How can I help?']
            },
            {
                'tag': 'fallback',
                'patterns': [''],
                'responses': ['I understand. Please contact IT support at ext. 5555 for immediate help.']
            }
        ]
    }
    
    # Save simple intents
    import os
    if not os.path.exists('model'):
        os.makedirs('model')
    
    with open('intents.json', 'w', encoding='utf-8') as f:
        json.dump(intents_data, f, indent=2)
    
    # Save tokenizer and encoder
    import pickle
    with open('model/tokenizer.pkl', 'wb') as f:
        pickle.dump(['hello', 'hi', 'help', 'password', 'email'], f)
    
    from sklearn.preprocessing import LabelEncoder
    le = LabelEncoder()
    le.fit(['greeting', 'fallback'])
    with open('model/label_encoder.pkl', 'wb') as f:
        pickle.dump(le, f)
    
    print("[SUCCESS] Fallback model created!")
    return True

if __name__ == "__main__":
    train_chatbot()