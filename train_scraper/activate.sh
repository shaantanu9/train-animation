#!/bin/bash
# Train Scraper Modular Environment Activation Script

echo "🚂 Activating Train Data Scraper Environment..."

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_PATH="$SCRIPT_DIR/../train_env"

# Check if virtual environment exists
if [ ! -d "$ENV_PATH" ]; then
    echo "❌ Virtual environment not found at $ENV_PATH"
    echo "Please run setup.py first."
    exit 1
fi

# Activate the virtual environment
source "$ENV_PATH/bin/activate"

# Set environment variables
export PYTHONPATH="$SCRIPT_DIR/src:$PYTHONPATH"
export TRAIN_SCRAPER_HOME="$SCRIPT_DIR"
export TRAIN_SCRAPER_CONFIG="$SCRIPT_DIR/config/default.json"

echo "✅ Environment activated successfully!"
echo "📍 Virtual Environment: $ENV_PATH"
echo "🏠 Project Directory: $SCRIPT_DIR"
echo ""
echo "Available commands:"
echo "  • python main.py test                    # Test environment"
echo "  • python main.py scrape 01139           # Scrape single train"
echo "  • python main.py batch --workers 5      # Batch scraping"
echo "  • python main.py process                # Process data"
echo "  • python main.py info                   # Show system info"
echo ""
echo "To deactivate: deactivate"
