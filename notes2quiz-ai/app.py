import os
import pandas as pd
import streamlit as st
import time
from question_generator import QuestionGenerator
from keyword_extractor import KeywordExtractor
from utils import initialize_session_state, reset_quiz, calculate_score, get_time_remaining, format_time, save_quiz_history

try:
    import plotly.express as px
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False

try:
    from PyPDF2 import PdfReader
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# Page configuration
st.set_page_config(
    page_title="Notes2Quiz AI",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .question-card {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 20px;
        margin: 10px 0;
        border-left: 5px solid #1f77b4;
        color: #333333 !important;
    }
    .question-card h4 {
        color: #333333 !important;
    }
    .question-card p {
        color: #666666 !important;
    }
    .score-display {
        font-size: 1.5rem;
        font-weight: bold;
        color: #28a745;
        text-align: center;
    }
    .timer-display {
        font-size: 1.2rem;
        color: #dc3545;
        text-align: center;
    }
    .keyword-tag {
        display: inline-block;
        background-color: #e9ecef;
        color: #495057 !important;
        padding: 5px 10px;
        margin: 2px;
        border-radius: 15px;
        font-size: 0.8rem;
    }
    .stTextArea textarea,
    .stTextInput input,
    .stFileUpload input,
    textarea,
    input,
    select {
        color: #111111 !important;
        background-color: #ffffff !important;
        caret-color: #111111 !important;
    }
    .stTextArea textarea {
        color: #111111 !important;
        background-color: #ffffff !important;
    }
    .stRadio label {
        color: #111111 !important;
    }
    .stTextInput input {
        color: #111111 !important;
        background-color: #ffffff !important;
    }
    .stButton button {
        color: white !important;
    }
    .stExpander {
        color: #111111 !important;
    }
    .stExpander summary {
        color: #111111 !important;
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Initialize session state
    initialize_session_state()

    # Sidebar
    with st.sidebar:
        st.title("📚 Notes2Quiz AI")
        st.markdown("---")

        # Navigation
        page = st.radio("Navigation", ["Home", "Quiz", "History", "About"])

        st.markdown("---")

        # Settings
        if page == "Quiz":
            st.subheader("Quiz Settings")
            time_limit = st.slider("Time Limit (minutes)", 1, 30, 5)
            st.session_state.time_limit = time_limit * 60

            num_questions = st.slider("Number of Questions", 5, 20, 10)

            if st.button("Generate New Quiz"):
                if st.session_state.get('notes_text', '').strip():
                    reset_quiz()
                    st.success("Quiz state cleared. Use the main panel to generate a fresh quiz from the loaded notes.")
                    st.rerun()
                else:
                    st.warning("Please paste notes or upload a file first before generating a new quiz.")

    # Main content
    if page == "Home":
        show_home_page()
    elif page == "Quiz":
        show_quiz_page()
    elif page == "History":
        show_history_page()
    elif page == "About":
        show_about_page()

def show_home_page():
    st.markdown('<h1 class="main-header">Welcome to Notes2Quiz AI</h1>', unsafe_allow_html=True)
    st.markdown("""
    Transform your study notes into interactive quizzes using advanced Natural Language Processing!

    ### How it works:
    1. 📝 **Input your notes**: Paste text or upload a .txt file
    2. 🧠 **AI Analysis**: Our NLP engine extracts key concepts and generates questions
    3. ❓ **Take the Quiz**: Answer multiple choice, true/false, and fill-in-the-blank questions
    4. 📊 **Get Results**: View your score and review explanations

    ### Features:
    - ✨ Multiple question types (MCQ, True/False, Fill in Blanks)
    - 🎯 Difficulty levels (Easy, Medium, Hard)
    - ⏱️ Timer functionality
    - 📈 Progress tracking
    - 🏆 Score calculation
    - 📚 Quiz history
    - 🌙 Dark mode support
    """)

    # Sample notes section
    st.markdown("---")
    st.subheader("Try with Sample Notes")

    sample_options = {
        "Machine Learning Basics": """
Machine Learning is a subset of artificial intelligence that enables computers to learn without being explicitly programmed.
It uses algorithms to identify patterns in data and make predictions. Supervised learning requires labeled training data,
while unsupervised learning finds hidden patterns in unlabeled data. Deep learning uses neural networks with multiple layers.
Common applications include image recognition, natural language processing, and recommendation systems.
""",
        "Python Programming": """
Python is a high-level programming language known for its simplicity and readability. It supports multiple programming paradigms
including object-oriented, imperative, and functional programming. Key features include dynamic typing, automatic memory management,
and extensive standard library. Python is widely used in web development, data science, automation, and AI applications.
Popular frameworks include Django for web development and TensorFlow for machine learning.
""",
        "World War II": """
World War II was a global war that lasted from 1939 to 1945. It involved most of the world's nations divided into two opposing
military alliances: the Allies and the Axis powers. The war began with Germany's invasion of Poland in 1939. Key events include
the Holocaust, the D-Day invasion, and the atomic bombings of Hiroshima and Nagasaki. The war resulted in approximately 70-85
million fatalities, making it the deadliest conflict in human history. The United Nations was established in 1945 to prevent
future wars.
"""
    }

    selected_sample = st.selectbox("Choose a sample topic:", list(sample_options.keys()))
    if st.button("Load Sample Notes"):
        st.session_state.notes_text = sample_options[selected_sample]
        st.success("Sample notes loaded! Go to Quiz page to start.")

def show_quiz_page():
    st.markdown('<h1 class="main-header">Quiz Time!</h1>', unsafe_allow_html=True)

    # Input section
    if not st.session_state.quiz_started:
        st.subheader("📝 Input Your Study Notes")

        col1, col2 = st.columns(2)

        with col1:
            notes_text = st.text_area(
                "Paste your notes here:",
                value=st.session_state.get('notes_text', ''),
                height=200,
                help="Paste your study notes or lecture notes here"
            )

        with col2:
            accepted_types = ['txt']
            if PDF_AVAILABLE:
                accepted_types.append('pdf')
            uploaded_file = st.file_uploader(f"Or upload a {', '.join(accepted_types).upper()} file", type=accepted_types)
            if uploaded_file is not None:
                try:
                    if uploaded_file.type == 'text/plain':
                        notes_text = uploaded_file.read().decode('utf-8')
                    elif uploaded_file.type == 'application/pdf' and PDF_AVAILABLE:
                        pdf_reader = PdfReader(uploaded_file)
                        notes_text = ""
                        for page in pdf_reader.pages:
                            notes_text += page.extract_text() + "\n"
                    else:
                        st.error(f"Unsupported file type: {uploaded_file.type}")
                        notes_text = ""
                    
                    if notes_text.strip():
                        st.success(f"File uploaded successfully! ({len(notes_text)} characters)")
                    else:
                        st.error("No text content found in the file. Please try a different file.")
                        notes_text = ""
                except Exception as e:
                    st.error(f"Error reading file: {str(e)}")
                    notes_text = ""

        if st.button("🚀 Generate Quiz", type="primary"):
            if notes_text.strip():
                # Validate text length
                if len(notes_text.strip()) < 50:
                    st.error("Please provide at least 50 characters of notes for better quiz generation.")
                else:
                    with st.spinner("Analyzing your notes and generating questions..."):
                        try:
                            # Initialize NLP components
                            keyword_extractor = KeywordExtractor()
                            question_generator = QuestionGenerator()

                            # Extract keywords
                            keywords = keyword_extractor.extract_keywords(notes_text)
                            
                            # Generate questions
                            questions = question_generator.generate_questions(notes_text)

                            if not questions:
                                st.error("Could not generate questions from the provided text. Please try with different content or more detailed notes.")
                            else:
                                # Store in session state
                                st.session_state.notes_text = notes_text
                                st.session_state.questions = questions
                                st.session_state.keywords = keywords
                                st.session_state.quiz_started = True
                                st.session_state.timer_start = time.time()

                                st.success(f"Generated {len(questions)} questions!")
                                st.rerun()
                        except Exception as e:
                            st.error(f"Error generating quiz: {str(e)}. Please try again.")
            else:
                st.error("Please enter some notes first!")

    # Quiz in progress
    elif not st.session_state.quiz_complete:
        if st.button("Regenerate Quiz from Loaded Notes"):
            if st.session_state.get('notes_text', '').strip():
                reset_quiz()
                st.session_state.questions = []
                st.session_state.quiz_started = False
                st.success("Quiz cleared. Generate a new quiz from the same notes.")
                st.rerun()
        show_quiz_interface()

    # Quiz completed
    else:
        show_quiz_results()

def show_quiz_interface():
    questions = st.session_state.questions
    current_q = st.session_state.current_question

    # Timer and progress
    col1, col2, col3 = st.columns([1, 2, 1])

    with col1:
        remaining_time = get_time_remaining()
        if remaining_time <= 0:
            st.session_state.quiz_complete = True
            st.rerun()
        st.markdown(f'<div class="timer-display">⏱️ {format_time(remaining_time)}</div>', unsafe_allow_html=True)

    with col2:
        progress = (current_q) / len(questions)
        st.progress(progress)
        st.markdown(f"<center>Question {current_q + 1} of {len(questions)}</center>", unsafe_allow_html=True)

    with col3:
        score_display = f"Score: {st.session_state.score}/{current_q}"
        st.markdown(f'<div class="score-display">{score_display}</div>', unsafe_allow_html=True)

    # Current question
    if current_q < len(questions):
        question = questions[current_q]

        st.markdown(f"""
        <div class="question-card">
            <h4>{question['question']}</h4>
            <p><strong>Difficulty:</strong> {question['difficulty'].capitalize()}</p>
            <p><strong>Type:</strong> {question['type'].replace('_', ' ').title()}</p>
        </div>
        """, unsafe_allow_html=True)

        # Answer input based on question type
        user_answer = None

        if question['type'] == 'mcq':
            options = question['options']
            user_answer = st.radio("Choose your answer:", options, key=f"q_{current_q}")

        elif question['type'] == 'true_false':
            user_answer = st.radio("Choose your answer:", ["True", "False"], key=f"q_{current_q}")
            user_answer = user_answer == "True"

        elif question['type'] == 'fill_blank':
            user_answer = st.text_input("Fill in the blank:", key=f"q_{current_q}")

        # Submit button
        if st.button("Submit Answer", type="primary"):
            # Check answer
            correct = False
            if question['type'] == 'mcq':
                correct = question['options'].index(user_answer) == question['correct_answer']
            elif question['type'] == 'true_false':
                correct = user_answer == question['correct_answer']
            elif question['type'] == 'fill_blank':
                correct = user_answer.lower().strip() == question['correct_answer'].lower().strip()

            # Store answer
            answer_record = {
                'question': question['question'],
                'user_answer': user_answer,
                'correct_answer': question['correct_answer'],
                'correct': correct,
                'explanation': question['explanation']
            }
            st.session_state.answers.append(answer_record)

            if correct:
                st.session_state.score += 1
                st.success("✅ Correct!")
            else:
                st.error("❌ Incorrect!")

            # Show explanation
            with st.expander("Show Explanation"):
                st.write(question['explanation'])

            # Next question
            st.session_state.current_question += 1

            if st.session_state.current_question >= len(questions):
                st.session_state.quiz_complete = True
                save_quiz_history(st.session_state.notes_text, calculate_score(), len(questions))

            time.sleep(1)  # Brief pause
            st.rerun()

def show_quiz_results():
    st.markdown('<h1 class="main-header">Quiz Complete!</h1>', unsafe_allow_html=True)

    final_score = calculate_score()
    total_questions = len(st.session_state.questions)

    # Score display
    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.markdown(f"""
        <div style="text-align: center; padding: 20px; background-color: #f8f9fa; border-radius: 10px;">
            <h2>Final Score</h2>
            <h1 style="color: #28a745; font-size: 3rem;">{final_score:.1f}%</h1>
            <p>{st.session_state.score} out of {total_questions} correct</p>
        </div>
        """, unsafe_allow_html=True)

    # Keywords display
    if 'keywords' in st.session_state:
        st.subheader("🔑 Key Concepts Extracted")
        keywords_html = "".join([f'<span class="keyword-tag">{kw}</span>' for kw, _ in st.session_state.keywords[:15]])
        st.markdown(keywords_html, unsafe_allow_html=True)

    # Review answers
    st.subheader("📋 Review Your Answers")

    for i, answer in enumerate(st.session_state.answers):
        with st.expander(f"Question {i+1}: {'✅' if answer['correct'] else '❌'}"):
            st.write(f"**Question:** {answer['question']}")
            st.write(f"**Your Answer:** {answer['user_answer']}")
            st.write(f"**Correct Answer:** {answer['correct_answer']}")
            st.write(f"**Explanation:** {answer['explanation']}")

    # Performance chart
    if st.session_state.answers and PLOTLY_AVAILABLE:
        correct_by_difficulty = {}
        for answer in st.session_state.answers:
            q_index = st.session_state.answers.index(answer)
            difficulty = st.session_state.questions[q_index]['difficulty']
            if difficulty not in correct_by_difficulty:
                correct_by_difficulty[difficulty] = {'correct': 0, 'total': 0}
            correct_by_difficulty[difficulty]['total'] += 1
            if answer['correct']:
                correct_by_difficulty[difficulty]['correct'] += 1

        # Create chart data
        difficulties = list(correct_by_difficulty.keys())
        percentages = [correct_by_difficulty[d]['correct'] / correct_by_difficulty[d]['total'] * 100 for d in difficulties]

        fig = px.bar(
            x=difficulties,
            y=percentages,
            title="Performance by Difficulty Level",
            labels={'x': 'Difficulty', 'y': 'Accuracy (%)'},
            color=difficulties,
            color_discrete_map={'easy': '#28a745', 'medium': '#ffc107', 'hard': '#dc3545'}
        )
        st.plotly_chart(fig)
    elif st.session_state.answers:
        st.info("Install plotly for performance charts: `pip install plotly`")

def show_history_page():
    st.markdown('<h1 class="main-header">Quiz History</h1>', unsafe_allow_html=True)

    if not st.session_state.quiz_history:
        st.info("No quiz history yet. Take a quiz to see your history!")
        return

    # Display history
    for i, attempt in enumerate(reversed(st.session_state.quiz_history)):
        with st.expander(f"Quiz {len(st.session_state.quiz_history) - i}: {attempt['timestamp']}"):
            st.write(f"**Notes Preview:** {attempt['notes_preview']}")
            st.write(f"**Score:** {attempt['score']:.1f}%")
            st.write(f"**Questions:** {attempt['total_questions']}")

def show_about_page():
    st.markdown('<h1 class="main-header">About Notes2Quiz AI</h1>', unsafe_allow_html=True)

    st.markdown("""
    ### 🎓 Educational Purpose
    This project demonstrates the application of Natural Language Processing (NLP) techniques in educational technology.
    It showcases how AI can transform passive learning materials into interactive assessment tools.

    ### 🧠 NLP Techniques Used
    - **Tokenization**: Breaking text into words and sentences
    - **Part-of-Speech (POS) Tagging**: Identifying grammatical categories
    - **Named Entity Recognition (NER)**: Extracting proper nouns and entities
    - **Keyword Extraction**: Identifying important concepts
    - **Sentence Segmentation**: Splitting text into meaningful sentences
    - **Question Generation**: Converting statements into questions

    ### 📚 Libraries & Frameworks
    - **Streamlit**: For the web interface
    - **spaCy**: For advanced NLP processing
    - **NLTK**: For basic NLP tasks
    - **Transformers**: For question generation (optional)
    - **OpenAI**: Optional GPT-based question refinement when `OPENAI_API_KEY` is set
    - **Plotly**: For data visualization

    ### 👨‍💻 Technical Implementation
    The system uses rule-based approaches combined with machine learning models to:
    1. Analyze input text for key concepts
    2. Generate diverse question types
    3. Create plausible distractors for multiple choice questions
    4. Assess answer accuracy
    5. Provide detailed explanations

    ### 🎯 Learning Outcomes
    This project helps students understand:
    - NLP preprocessing techniques
    - Text analysis and feature extraction
    - Question generation algorithms
    - Web application development with Streamlit
    - Session state management
    - User interface design principles
    """)

if __name__ == "__main__":
    main()