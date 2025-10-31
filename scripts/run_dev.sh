#!/bin/bash
# Development run script for KumoRFM Agent

set -e

echo "🛰️  Starting KumoRFM Agent (Development Mode)"
echo "============================================="
echo ""

# Check if virtual environment is activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

# Set development environment
export DEBUG_MODE=true
export LOG_LEVEL=DEBUG

# Run application
echo "Launching application..."
python app.py --dev --host 127.0.0.1 --port 7860
