# Notes2Quiz AI

An intelligent NLP-powered web application that converts study notes into interactive quizzes.

## Features

- 📝 **Text Input**: Paste notes or upload .txt files
- 🧠 **NLP Analysis**: Extracts keywords and concepts using spaCy
- ❓ **Question Generation**: Creates MCQs, True/False, and Fill-in-Blanks
- 🎯 **Difficulty Levels**: Easy, Medium, and Hard questions
- ⏱️ **Timer Functionality**: Configurable time limits
- 📊 **Progress Tracking**: Real-time quiz progress
- 🏆 **Score Calculation**: Instant results with explanations
- 📚 **Quiz History**: Stores previous quiz attempts
- 🌙 **Modern UI**: Responsive design with dark mode support

## NLP Techniques Demonstrated

- **Tokenization & POS Tagging**: Using spaCy for grammatical analysis
- **Named Entity Recognition**: Extracting important entities
- **Keyword Extraction**: Identifying key concepts and terms
- **Sentence Segmentation**: Breaking text into meaningful units
- **Question Generation**: Converting statements to questions
- **Distractor Generation**: Creating plausible wrong answers

## Quick Start

1. **Navigate to the project directory**:
   ```bash
   cd notes2quiz-ai
   ```

2. **Run the setup script** (optional, installs dependencies):
   ```bash
   ./setup.sh
   ```

3. **Run the application**:
   ```bash
   streamlit run app.py
   ```

4. **Optional: set OpenAI API key** for improved question quality if you have one:
   ```bash
   export OPENAI_API_KEY="your_openai_key_here"
   ```

5. **Open your browser** to http://localhost:8501

## Features Implemented

✅ **Text Input**: Paste notes or upload .txt files
✅ **NLP Analysis**: Extracts keywords and concepts (spaCy or basic fallback)
✅ **Question Generation**: Creates MCQs, True/False, and Fill-in-Blanks
✅ **Difficulty Levels**: Easy, Medium, and Hard questions
✅ **Timer Functionality**: Configurable time limits
✅ **Progress Tracking**: Real-time quiz progress
✅ **Score Calculation**: Instant results with explanations
✅ **Quiz History**: Stores previous quiz attempts
✅ **Modern UI**: Responsive design with educational styling
✅ **Sample Notes**: Pre-loaded examples for testing

## NLP Techniques Demonstrated

- **Tokenization & POS Tagging**: Using spaCy for grammatical analysis
- **Named Entity Recognition**: Extracting important entities
- **Keyword Extraction**: Identifying key concepts and terms
- **Sentence Segmentation**: Breaking text into meaningful units
- **Question Generation**: Converting statements to questions
- **Distractor Generation**: Creating plausible wrong answers

## Current Status

✅ **Application Running**: The app is currently running at http://localhost:8501
✅ **All Features Implemented**: Complete NLP mini project with web interface
✅ **Error Handling**: Graceful fallbacks when advanced NLP libraries are unavailable
✅ **Educational Value**: Well-commented code demonstrating NLP concepts

## Project Structure

```
notes2quiz-ai/
│
├── app.py                 # Main Streamlit application
├── question_generator.py  # Question generation logic
├── keyword_extractor.py   # Keyword and entity extraction
├── utils.py              # Helper functions and session management
├── requirements.txt      # Python dependencies
├── setup.sh              # Setup script for easy installation
├── README.md             # This documentation
├── assets/               # Static assets (images, CSS)
└── sample_notes/         # Example study notes
    ├── machine_learning.txt
    └── python_programming.txt
```

## Dependencies

- **streamlit**: Web application framework
- **spacy**: Advanced NLP processing
- **nltk**: Basic NLP utilities
- **transformers**: Question generation models (optional)
- **openai**: Optional GPT-based question generation support
- **plotly**: Data visualization
- **pandas**: Data manipulation

## Educational Value

This project demonstrates practical applications of NLP in education:

- **Text Analysis**: How to process and understand written content
- **Question Generation**: Automated creation of assessment materials
- **User Interface Design**: Creating intuitive educational tools
- **Session Management**: Handling user state in web applications
- **Data Visualization**: Presenting quiz results effectively

## Customization

The code is well-commented and modular, making it easy to:

- Add new question types
- Implement different NLP models
- Modify the UI styling
- Extend quiz features
- Integrate with other AI services

## Troubleshooting

**Common Issues:**

1. **spaCy model not found**: Run `python -m spacy download en_core_web_sm`
2. **Transformers pipeline fails**: The app falls back to rule-based generation
3. **Memory issues**: Reduce the number of questions or text length
4. **Port already in use**: Streamlit will suggest an alternative port

**Performance Tips:**

- Use shorter notes for faster processing
- Limit questions to 10-15 for better performance
- Ensure sufficient RAM for large texts

## Academic Presentation Tips

When presenting this project:

1. **Demonstrate the NLP pipeline**: Show how text is processed step-by-step
2. **Explain question generation logic**: Walk through the algorithms used
3. **Highlight educational benefits**: Discuss how AI enhances learning
4. **Show code quality**: Emphasize clean, documented code
5. **Discuss limitations**: Be honest about current constraints and future improvements

## Future Enhancements

Potential improvements for the project:

- Integration with more advanced language models (GPT, BERT)
- Support for multiple languages
- Question difficulty calibration using ML
- Export quiz results to PDF
- User accounts and progress tracking
- Integration with learning management systems

---

**Built with ❤️ for educational purposes**