# -*- coding: utf-8 -*-
"""
app.py - TechSupport AI Backend
Primary: Groq LLM API
Fallback: Smart rule-based IT knowledge base (smart_fallback.py)
"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from flask import Flask, request, jsonify
from flask_cors import CORS
import requests as http_requests
from smart_fallback import get_smart_response

# ── Groq config ────────────────────────────────────────────────────────────
# IMPORTANT: Replace with a fresh key from https://console.groq.com/keys
GROQ_API_KEY = "YOUR_GROQ_API_KEY_HERE"
GROQ_MODEL   = "llama-3.1-8b-instant"
GROQ_URL     = "https://api.groq.com/openai/v1/chat/completions"

SYSTEM_PROMPT = """You are a professional and friendly IT Support Chatbot for a company.
Your job is to help employees with their technical problems clearly and concisely.
Always give step-by-step solutions when troubleshooting.
Use markdown formatting (bold, numbered lists, code blocks) for clarity.
Keep responses under 300 words unless the problem is complex.
Topics you handle: passwords, email, VPN, printers, networks, software, hardware, security, 2FA, and general IT queries.
If a user seems stressed, be empathetic and offer a quick stress-relief tip."""

groq_available = GROQ_API_KEY != "PASTE_YOUR_NEW_GROQ_KEY_HERE" and len(GROQ_API_KEY) > 20


def get_groq_response(user_message: str) -> str | None:
    """Call Groq API. Returns None if unavailable/key invalid."""
    if not groq_available:
        return None
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": user_message}
        ],
        "temperature": 0.5,
        "max_tokens": 900
    }
    try:
        r = http_requests.post(GROQ_URL, headers=headers, json=payload, timeout=12)
        if r.status_code == 200:
            return r.json()["choices"][0]["message"]["content"]
        else:
            err = r.json().get("error", {})
            print(f"[GROQ] Error {r.status_code}: {err.get('message','unknown')}")
            return None
    except Exception as exc:
        print(f"[GROQ] Exception: {exc}")
        return None


# ── Flask app ──────────────────────────────────────────────────────────────
app = Flask(__name__)
CORS(app)

print("=" * 50)
print("  TECHSUPPORT AI - BACKEND SERVER")
if groq_available:
    print("  Mode: Groq LLM (primary) + Smart Fallback")
else:
    print("  Mode: Smart Fallback only")
    print("  [!] Add a valid Groq key to enable LLM mode.")
print("=" * 50)


@app.route('/')
def home():
    return jsonify({
        "message": "TechSupport AI API is running!",
        "status": "healthy",
        "groq_enabled": groq_available,
        "model": GROQ_MODEL if groq_available else "smart-fallback"
    })


@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        "status": "healthy",
        "service": "TechSupport-AI",
        "groq_enabled": groq_available,
        "model_loaded": True
    })


@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json(force=True)
        user_message = (data.get('message') or '').strip()

        if not user_message:
            return jsonify({"error": "No message provided"}), 400

        print(f"[IN ] {user_message}")

        # 1️⃣ Try Groq LLM
        response = get_groq_response(user_message)
        source   = "groq_llm"

        # 2️⃣ Smart rule-based fallback
        if not response:
            response = get_smart_response(user_message)
            source   = "smart_fallback"

        print(f"[OUT] Source={source}  Len={len(response)}")

        return jsonify({
            "response":     response,
            "intent":       source,
            "probability":  "1.0",
            "user_message": user_message
        })

    except Exception as exc:
        print(f"[ERR] /chat exception: {exc}")
        return jsonify({
            "response": "I'm experiencing technical difficulties. Please contact IT support at Ext. 9999.",
            "intent":   "error",
            "probability": "0",
            "user_message": data.get('message', '') if 'data' in locals() else ''
        }), 500


if __name__ == '__main__':
    print(f"Starting server on http://localhost:5000")
    print("Press Ctrl+C to stop")
    print("-" * 50)
    app.run(debug=False, port=5000, host='0.0.0.0')