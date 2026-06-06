import os

def clean_unicode_from_file(file_path):
    """Remove Unicode emojis from a file"""
    unicode_emojis = {
        '🤖': ' ',
        '✅': '[SUCCESS]',
        '⚠️': '[WARNING]',
        '🚀': '',
        '📁': '',
        '🔍': '',
        '🎯': '',
        '❓': '',
        '📋': '',
        '⏳': '',
        '🔧': '',
        '🎉': '',
        '💡': '',
        '🚧': '',
        '✨': ''
    }
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Replace Unicode characters
        for emoji, replacement in unicode_emojis.items():
            content = content.replace(emoji, replacement)
        
        # Also replace Unicode escape sequences
        content = content.replace('\\U0001f916', ' ')  # Robot emoji
        content = content.replace('\\u2705', '[SUCCESS]')  # Check mark
        content = content.replace('\\u26a0\\ufe0f', '[WARNING]')  # Warning
        content = content.replace('\\u2705', '[SUCCESS]')
        content = content.replace('\\u26a0\\ufe0f', '[WARNING]')
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"Cleaned: {file_path}")
        return True
        
    except Exception as e:
        print(f"Error cleaning {file_path}: {e}")
        return False

def main():
    print("Cleaning Unicode characters from Python files...")
    
    # Clean all Python files
    files_to_clean = []
    
    # Backend files
    backend_files = ['app.py', 'chatbot_model.py', 'train_model.py', 'utils.py']
    for file in backend_files:
        path = f"backend/{file}"
        if os.path.exists(path):
            files_to_clean.append(path)
    
    # Clean each file
    for file_path in files_to_clean:
        clean_unicode_from_file(file_path)
    
    print("\n✅ All files cleaned! Now run the chatbot:")
    print("python run.py")

if __name__ == "__main__":
    main()