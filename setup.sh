#!/bin/bash
# One-time setup script
# Run: chmod +x setup.sh && ./setup.sh

set -e

echo "Setting up job scraper..."

# Install dependencies
pip3 install -r requirements.txt

# Create .env from example if it doesn't exist
if [ ! -f .env ]; then
    cp .env.example .env
    echo ""
    echo ">>> IMPORTANT: Add your OpenAI API key to .env"
    echo "    Open .env and replace: sk-your-key-here"
    echo ""
fi

echo "Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Add your OpenAI API key to .env"
echo "  2. Run: python3 main.py"
echo "  3. Check daily_digest_YYYY-MM-DD.md for results"
