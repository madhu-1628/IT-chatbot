# -*- coding: utf-8 -*-
"""
run.py - TechSupport AI launcher
Starts the Flask backend and opens the frontend in a browser.
Fixed: no global os.chdir(); all subprocess calls use cwd= instead.
"""
import io
import sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

import os
import subprocess
import webbrowser
import time
import atexit
from threading import Thread

# ── Paths (all relative to this file's directory) ─────────────────────────
BASE_DIR     = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR  = os.path.join(BASE_DIR, 'backend')
FRONTEND_DIR = os.path.join(BASE_DIR, 'frontend')
MODEL_PATH   = os.path.join(BACKEND_DIR, 'model', 'chatbot_model.h5')

backend_process = None


# ── Cleanup ───────────────────────────────────────────────────────────────
def cleanup():
    global backend_process
    if backend_process and backend_process.poll() is None:
        print("\n🛑 Shutting down backend server…")
        backend_process.terminate()
        try:
            backend_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            backend_process.kill()
        print("✅ Backend stopped.")

atexit.register(cleanup)


# ── Dependency check ──────────────────────────────────────────────────────
def check_dependencies():
    print("🔍 Checking core dependencies…")
    required = {
        'flask':      'flask',
        'flask_cors': 'flask-cors',
        'requests':   'requests',
        'numpy':      'numpy',
    }
    missing = []
    for module, pkg in required.items():
        try:
            __import__(module)
            print(f"  ✓ {pkg}")
        except ImportError:
            print(f"  ✗ {pkg}  ← MISSING")
            missing.append(pkg)

    if missing:
        print(f"\n❌ Missing packages: {missing}")
        print("Installing now…")
        subprocess.run(
            [sys.executable, '-m', 'pip', 'install', '--quiet'] + missing,
            check=True
        )
        print("✅ Packages installed. Re-run this script if errors persist.\n")
    else:
        print("✅ All core dependencies found.\n")


# ── Model training ────────────────────────────────────────────────────────
def train_model_if_needed():
    if os.path.exists(MODEL_PATH):
        print("✅ Using existing trained model.\n")
        return

    print("🧠 Training chatbot model (first-time setup)…")
    result = subprocess.run(
        [sys.executable, 'train_model.py'],
        cwd=BACKEND_DIR,
        capture_output=True,
        text=True
    )
    if result.stdout:
        print(result.stdout)
    if result.returncode != 0:
        print("⚠️  Training warnings/errors:")
        print(result.stderr)

    if os.path.exists(MODEL_PATH):
        print("✅ Model training complete.\n")
    else:
        print("⚠️  Model not found – running in fallback/Groq-only mode.\n")


# ── Backend server ────────────────────────────────────────────────────────
def run_backend():
    global backend_process
    print("🚀 Starting Flask backend on http://localhost:5000 …")
    backend_process = subprocess.Popen(
        [sys.executable, 'app.py'],
        cwd=BACKEND_DIR,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        universal_newlines=True,
        env={**os.environ, 'PYTHONUNBUFFERED': '1'}
    )
    for line in backend_process.stdout:
        print(f"  [BACKEND] {line}", end='')


# ── Wait for backend to be ready ──────────────────────────────────────────
def wait_for_backend(timeout=30):
    try:
        import requests as req
    except ImportError:
        time.sleep(4)
        return True

    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            r = req.get('http://localhost:5000/health', timeout=2)
            if r.status_code == 200:
                return True
        except Exception:
            pass
        time.sleep(1)
    return False


# ── Open frontend ─────────────────────────────────────────────────────────
def open_frontend():
    login_path = os.path.join(FRONTEND_DIR, 'login.html')
    url = f'file:///{login_path.replace(os.sep, "/")}'
    try:
        webbrowser.open(url)
        print(f"[OK] Browser opened: {url}")
    except Exception:
        print(f"[INFO] Open manually: {login_path}")


# ── Main ──────────────────────────────────────────────────────────────────
def main():
    print("=" * 60)
    print("  [BOT]  TECHSUPPORT AI - GROQ-POWERED IT CHATBOT")
    print("=" * 60)

    # Create necessary directories
    os.makedirs(os.path.join(BACKEND_DIR, 'model'), exist_ok=True)

    check_dependencies()
    train_model_if_needed()

    # Start backend in background thread
    t = Thread(target=run_backend, daemon=True)
    t.start()

    print("[..] Waiting for backend to come online...")
    ready = wait_for_backend(timeout=30)

    if ready:
        print("[OK] Backend is live!\n")
    else:
        print("[WARN]  Backend did not respond in time - opening frontend anyway.\n")

    open_frontend()

    print()
    print("=" * 60)
    print("  [ON]  CHATBOT IS RUNNING")
    print("  Backend  : http://localhost:5000")
    print(f"  Frontend : {os.path.join(FRONTEND_DIR, 'login.html')}")
    print("  Press Ctrl+C to stop.")
    print("=" * 60)

    try:
        while True:
            time.sleep(1)
            if backend_process and backend_process.poll() is not None:
                print("\n[ERR] Backend exited unexpectedly. Check the logs above.")
                break
    except KeyboardInterrupt:
        print("\n[BYE] Shutting down...")
    finally:
        cleanup()


if __name__ == '__main__':
    main()