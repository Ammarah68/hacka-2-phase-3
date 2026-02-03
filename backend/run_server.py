import os
import sys
from dotenv import load_dotenv
from src.main import app
import uvicorn

# Load environment variables
load_dotenv()

def run_server():
    # Try to run on port 8000, if unavailable try alternative ports
    ports_to_try = [8000, 8080, 5000, 3000]

    for port in ports_to_try:
        try:
            print(f"Attempting to start server on port {port}...")
            uvicorn.run(app, host="127.0.0.1", port=port, reload=False)
            return  # Exit if successful
        except OSError as e:
            print(f"Failed to start on port {port}: {e}")
            if port == ports_to_try[-1]:  # Last port in the list
                print("Could not bind to any of the available ports.")
                print("Please check if:")
                print("1. Another instance of the server is already running")
                print("2. You have sufficient permissions")
                print("3. Windows firewall is not blocking the connection")
                sys.exit(1)
            else:
                print(f"Trying next port...")
                continue

if __name__ == "__main__":
    run_server()