import threading
import webview
import subprocess
import time
import sys
import os

def start_streamlit():
    try:
        # Get the correct path to app.py
        if getattr(sys, 'frozen', False):
            # Running in a bundle
            app_path = os.path.join(sys._MEIPASS, "app.py")
            # Use the bundled Python to run streamlit as a module
            process = subprocess.Popen([
                sys.executable, "-m", "streamlit", "run", app_path,
                "--server.headless", "true",
                "--server.port", "8501",
                "--server.address", "127.0.0.1"
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        else:
            # Running in development
            app_path = os.path.join(os.path.dirname(__file__), "app.py")
            process = subprocess.Popen([
                "streamlit", "run", app_path,
                "--server.headless", "true",
                "--server.port", "8501",
                "--server.address", "127.0.0.1"
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        # Wait a bit for the server to start
        time.sleep(5)  # Increased wait time
        return process
    except Exception as e:
        print(f"Error starting Streamlit: {e}")
        return None

# Start Streamlit server
streamlit_process = start_streamlit()

if streamlit_process:
    # Give it a moment to fully start
    time.sleep(2)

    # Create webview window
    webview.create_window("SchedLogic Simulator", "http://127.0.0.1:8501", width=1200, height=800)
    webview.start()

    # Clean up when webview closes
    streamlit_process.terminate()
    streamlit_process.wait()
else:
    print("Failed to start Streamlit server")
