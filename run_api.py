"""
Run the Flask API server
"""

import os
import sys

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from api.app import app, initialize

if __name__ == '__main__':
    print("=" * 50)
    print("🧠 Seizure Detection API")
    print("=" * 50)
    
    initialize()
    
    print("\n🚀 Starting server on http://localhost:5000")
    print("=" * 50)
    
    app.run(debug=True, port=5000)