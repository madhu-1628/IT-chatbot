import nltk
import numpy as np
from nltk.stem import WordNetLemmatizer
import pickle
import json
import random

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('corpora/wordnet')
except:
    nltk.download('punkt')
    nltk.download('wordnet')

lemmatizer = WordNetLemmatizer()

def clean_text(text):
    """Clean and tokenize text"""
    tokens = nltk.word_tokenize(text.lower())
    tokens = [lemmatizer.lemmatize(token) for token in tokens]
    return tokens

def bag_of_words(text, vocab):
    """Create bag of words array"""
    tokens = clean_text(text)
    bag = [0] * len(vocab)
    for w in tokens:
        for i, word in enumerate(vocab):
            if word == w:
                bag[i] = 1
    return np.array(bag)

def load_intents(file_path='intents.json'):
    """Load intents from JSON file with UTF-8 encoding"""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return json.load(file)
    except:
        # Try with different encoding if UTF-8 fails
        with open(file_path, 'r', encoding='utf-8-sig') as file:
            return json.load(file)