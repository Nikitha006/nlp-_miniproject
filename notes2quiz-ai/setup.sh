#!/bin/bash

# Notes2Quiz AI Setup Script

echo "Setting up Notes2Quiz AI..."

# Check if we're in the right directory
if [ ! -f "requirements.txt" ]; then
    echo "Error: requirements.txt not found. Please run this script from the notes2quiz-ai directory."
    exit 1
fi

# Install dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Try to download spaCy model
echo "Setting up spaCy language model..."
python -c "import spacy; spacy.cli.download('en_core_web_sm')" 2>/dev/null || echo "spaCy model download failed, but app will work with basic functionality."

echo "Setup complete!"
echo ""
echo "To run the application:"
echo "  streamlit run app.py"
echo ""
echo "The app will be available at http://localhost:8501"