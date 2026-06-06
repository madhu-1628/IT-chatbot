import json
import os

def fix_intents_encoding():
    """Fix encoding issues in intents.json"""
    file_path = 'backend/intents.json'
    
    # Read with different encodings
    encodings = ['utf-8', 'utf-8-sig', 'latin-1', 'cp1252']
    
    for encoding in encodings:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                data = json.load(f)
            print(f"✓ Successfully read with {encoding}")
            
            # Save with UTF-8
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print("✓ Saved with UTF-8 encoding")
            return True
        except Exception as e:
            print(f"✗ Failed with {encoding}: {e}")
    
    print("❌ Could not fix encoding. Creating new intents file...")
    # Create new intents file
    new_intents = {
        "intents": [
            {
                "tag": "greeting",
                "patterns": ["Hello", "Hi", "Hey"],
                "responses": ["Hello! I'm your IT assistant. How can I help?"]
            },
            {
                "tag": "help",
                "patterns": ["Help", "Support", "Issue"],
                "responses": ["I'm here to help. Please describe your IT problem."]
            }
        ]
    }
    
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(new_intents, f, indent=2, ensure_ascii=False)
    print("✅ Created new intents file")
    return True

def check_model_files():
    """Check if model files exist"""
    files = ['backend/model/chatbot_model.h5', 
             'backend/model/tokenizer.pkl', 
             'backend/model/label_encoder.pkl']
    
    all_exist = True
    for file in files:
        if os.path.exists(file):
            print(f"✓ {file} exists")
        else:
            print(f"✗ {file} missing")
            all_exist = False
    
    return all_exist

def main():
    print("🔧 FIXING ENCODING AND MODEL ISSUES")
    print("="*50)
    
    # Create model directory if it doesn't exist
    os.makedirs('backend/model', exist_ok=True)
    
    # Fix intents encoding
    fix_intents_encoding()
    
    print("\n" + "="*50)
    print("🎯 NOW RUN THESE COMMANDS:")
    print("="*50)
    print("1. First, train the model:")
    print("   cd backend")
    print("   python train_model.py")
    print("\n2. Then run the chatbot:")
    print("   cd ..")
    print("   python run.py")
    print("\nOR run directly:")
    print("   python run.py")
    print("="*50)

if __name__ == "__main__":
    main()