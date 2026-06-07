import streamlit as st
import time
from datetime import datetime

def initialize_session_state():
    """Initialize Streamlit session state variables."""
    if 'quiz_started' not in st.session_state:
        st.session_state.quiz_started = False
    if 'questions' not in st.session_state:
        st.session_state.questions = []
    if 'current_question' not in st.session_state:
        st.session_state.current_question = 0
    if 'score' not in st.session_state:
        st.session_state.score = 0
    if 'answers' not in st.session_state:
        st.session_state.answers = []
    if 'quiz_history' not in st.session_state:
        st.session_state.quiz_history = []
    if 'timer_start' not in st.session_state:
        st.session_state.timer_start = None
    if 'time_limit' not in st.session_state:
        st.session_state.time_limit = 300  # 5 minutes default
    if 'quiz_complete' not in st.session_state:
        st.session_state.quiz_complete = False

def reset_quiz():
    """Reset quiz state for a new quiz."""
    st.session_state.quiz_started = False
    st.session_state.questions = []
    st.session_state.current_question = 0
    st.session_state.score = 0
    st.session_state.answers = []
    st.session_state.timer_start = None
    st.session_state.quiz_complete = False

def calculate_score():
    """Calculate the final score."""
    if not st.session_state.questions:
        return 0
    correct = sum(1 for ans in st.session_state.answers if ans.get('correct', False))
    return (correct / len(st.session_state.questions)) * 100

def get_time_remaining():
    """Get remaining time in seconds."""
    if st.session_state.timer_start is None:
        return st.session_state.time_limit
    elapsed = time.time() - st.session_state.timer_start
    remaining = st.session_state.time_limit - elapsed
    return max(0, remaining)

def format_time(seconds):
    """Format seconds into MM:SS."""
    mins = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{mins:02d}:{secs:02d}"

def save_quiz_history(notes_text, score, total_questions):
    """Save quiz attempt to history."""
    attempt = {
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'notes_preview': notes_text[:100] + "..." if len(notes_text) > 100 else notes_text,
        'score': score,
        'total_questions': total_questions
    }
    st.session_state.quiz_history.append(attempt)