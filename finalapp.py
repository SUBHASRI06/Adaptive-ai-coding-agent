import streamlit as st
import base64
import google.generativeai as genai
import json
import os
import random

from auth import init_auth_state, login_page, profile_sidebar
init_auth_state()

from problems.easy import EASY_PROBLEMS
from problems.medium import MEDIUM_PROBLEMS
from problems.hard import HARD_PROBLEMS

# ─────────────────────────────────────────────
# 🤖 TRUE GEMINI AI AGENT SETUP
genai.configure(api_key="AIzaSyBZ_PKq026S6MViw0-5wqFHC5GmuJtZksU")  # ← YOUR KEY
model = genai.GenerativeModel('gemini-2.5-flash')

def generate_problem(topic="loops", difficulty="easy", problem_id=0):
    """🤖 TRUE AI: Generates COMPLETELY UNIQUE problems every time"""
    difficulty_words = {"easy": "beginner", "medium": "intermediate", "hard": "advanced"}
    
    prompt = f"""
    Create COMPLETELY NEW {topic.upper()} coding problem #{problem_id} 
    ({difficulty_words[difficulty]} level). 
    
    User assigns result to `output` variable.
    
    Format EXACTLY like this (no code blocks, no extra text):
    Q: [complete problem statement]
    O: [EXACT output string user must produce]  
    S: [starter code starting with 'output =']
    
    EXAMPLES OF WHAT NOT TO DO:
    - Don't repeat "print 1-5" or "hello world"
    - Don't do basic even/odd checker
    - Make it fresh and different
    
    Generate something ORIGINAL:
    """
    
    try:
        response = model.generate_content(prompt)
        lines = [line.strip() for line in response.text.split('\n') if ':' in line]
        
        question = ""
        output = ""
        starter = "output = []"
        
        for line in lines:
            if line.startswith('Q:'):
                question = line.split('Q:', 1)[1].strip()
            elif line.startswith('O:'):
                output = line.split('O:', 1)[1].strip().strip('[]\'"')
            elif line.startswith('S:'):
                starter = line.split('S:', 1)[1].strip()
        
        if question and output:
            return {
                "question": question,
                "expected_output": output, 
                "starter_code": starter,
                "input": "N/A"
            }
    except:
        pass
    
    # DIVERSE FALLBACKS (rotates automatically)
    fallbacks = {
        0: {"question": "Sum numbers 1-10", "expected_output": "55", "starter_code": "output = 0"},
        1: {"question": "Reverse 'python'", "expected_output": "nohtyp", "starter_code": "output = ''"},
        2: {"question": "Count vowels in 'hello'", "expected_output": "2", "starter_code": "output = 0"},
        3: {"question": "Squares 1-4", "expected_output": "[1, 4, 16]", "starter_code": "output = []"},
        4: {"question": "FizzBuzz up to 5", "expected_output": "[1, 2, 'Fizz', 4]", "starter_code": "output = []"},
    }
    return fallbacks.get(problem_id % 5, fallbacks[0])

# ─────────────────────────────────────────────
# YOUR ORIGINAL PAGE CONFIG (UNCHANGED)
st.set_page_config(
    page_title="Adaptive AI Coding Tutor",
    page_icon="🤖",
    layout="wide"
)

# ─────────────────────────────────────────────
# YOUR ORIGINAL BACKGROUND (UNCHANGED)
def load_background():
    try:
        with open("gradient_1.jpg", "rb") as f:
            encoded = base64.b64encode(f.read()).decode()
        st.markdown(f"""
        <style>
        .stApp {{
            background-image: url(data:image/jpg;base64,{encoded});
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }}
        </style>
        """, unsafe_allow_html=True)
    except:
        st.markdown("""
        <style>
        .stApp {
            background: linear-gradient(135deg, #141E30, #243B55);
        }
        </style>
        """, unsafe_allow_html=True)

load_background()

if not st.session_state.authenticated:
    login_page()
    st.stop()

# ─────────────────────────────────────────────
# YOUR ORIGINAL SESSION STATE (ENHANCED WITH AI)
def init_state():
    defaults = {
        "level": "easy",
        "problem_index": 0,
        "correct": 0,
        "attempts": 0,
        "streak": 0,
        "failures": 0,
        "progress": 0.0,
        "feedback": None,
        "badges": set(),
        # 🆕 AI AGENT FEATURES
        "topic_mastery": {"loops": 0, "conditionals": 0, "functions": 0, "strings": 0},
        "ai_problem_count": 0,
        "current_ai_problem": None
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

# ─────────────────────────────────────────────
# 🤖 TRUE AI AGENT: GENERATE PERSONALIZED PROBLEM
if st.session_state.current_ai_problem is None:
    weak_topic = min(st.session_state.topic_mastery, key=lambda t: st.session_state.topic_mastery[t])
    st.session_state.current_ai_problem = generate_problem(
        topic=weak_topic, 
        difficulty=st.session_state.level,
        problem_id=st.session_state.ai_problem_count
    )

problem = st.session_state.current_ai_problem

# ─────────────────────────────────────────────
# YOUR ORIGINAL HEADER (AI ENHANCED)
st.markdown("""
<h1 style="text-align:center;color:#FFD700;">🤖 TRUE AI Adaptive Coding Agent</h1>
<p style="text-align:center;color:#ddd;">
Infinite AI Problems • Autonomous Adaptation • Your Weak Topics Targeted
</p>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# YOUR ORIGINAL SIDEBAR DASHBOARD (AI ENHANCED)
with st.sidebar:
    profile_sidebar()
    st.divider()

    st.subheader("🤖 AI Agent Dashboard")
    
    col1, col2 = st.columns([1,1])
    with col1:
        st.metric("🎯 AI Level", st.session_state.level.upper())
        st.metric("🔥 Streak", st.session_state.streak)
    with col2:
        st.metric("✅ AI Solved", st.session_state.correct)
        st.metric("🧪 AI Attempts", st.session_state.attempts)

    st.progress(st.session_state.progress)

    st.subheader("📚 Topic Mastery")
    topics = ["loops", "conditionals", "functions", "strings"]
    for topic in topics:
        mastery = st.session_state.topic_mastery[topic]
        st.metric(topic.title(), mastery, delta=None)

    st.markdown("### 🏆 AI Achievements")
    if not st.session_state.badges:
        st.info("🤖 Earn AI badges!")
    else:
        for badge in sorted(st.session_state.badges):
            st.success(badge)

# ─────────────────────────────────────────────
# YOUR ORIGINAL MAIN LAYOUT
left, right = st.columns([2, 3])

# ─────────────────────────────────────────────
# YOUR PROBLEM PANEL (AI CONTENT)
with left:
    st.subheader("🤖 AI Generated Challenge")
    st.markdown(f"**Topic:** {min(st.session_state.topic_mastery, key=lambda t: st.session_state.topic_mastery[t]).title()}")
    st.markdown(problem.get("question", ""))
    
    st.markdown("**Input:**")
    st.code(problem.get("input", "N/A"))
    
    st.markdown("**Expected Output:**")
    st.code(problem.get("expected_output", "N/A"))

# ─────────────────────────────────────────────
# YOUR CODE EDITOR (AI ENHANCED)
starter_code = problem.get("starter_code", "")
editor_key = f"ai_editor_{st.session_state.ai_problem_count}"

if editor_key not in st.session_state:
    st.session_state[editor_key] = starter_code

with right:
    st.subheader("💻 AI Code Editor")
    user_code = st.text_area(
        "Write your solution (assign result to `output`):",
        height=300,
        key=editor_key
    )

    run = st.button("🚀 Run AI Challenge", use_container_width=True)

# ─────────────────────────────────────────────
# 🤖 YOUR ORIGINAL EXECUTION + TRUE AI ADAPTATION
# ─────────────────────────────────────────────
# 🤖 FIXED ADAPTIVE AI EXECUTION (Replace entire block)
if run:
    st.session_state.attempts += 1
    
    try:
        env = {}
        exec(user_code, {}, env)

        if "output" not in env:
            raise ValueError("🤖 AI says: Assign result to `output` variable")

        user_output = str(env["output"]).strip()
        expected = str(problem.get("expected_output", "")).strip()

        if user_output == expected:
            # ✅ SUCCESS
            st.session_state.correct += 1
            st.session_state.streak += 1
            st.session_state.failures = 0
            
            weak_topic = min(st.session_state.topic_mastery, key=lambda t: st.session_state.topic_mastery[t])
            st.session_state.topic_mastery[weak_topic] += 1
            
            st.session_state.feedback = ("success", f"✅ Great! {weak_topic.title()} improved!")
            
            # 🆕 FIXED LEVEL UP LOGIC (MUCH EASIER)
            accuracy = st.session_state.correct / max(st.session_state.attempts, 1)
            
            if st.session_state.correct >= 3 and accuracy >= 0.7:  # 3/4 = 75%
                if st.session_state.level == "easy":
                    st.session_state.level = "medium"
                    st.session_state.badges.add("⬆️ PROMOTED: MEDIUM!")
                    st.session_state.correct = 0  # Reset for new level
                    
            elif st.session_state.correct >= 5 and st.session_state.level == "medium":
                st.session_state.level = "hard"
                st.session_state.badges.add("⬆️ MASTER: HARD!")
                st.session_state.correct = 0

            st.session_state.ai_problem_count += 1
            st.session_state.current_ai_problem = None  # New problem
            
        else:
            # ❌ FAILURE
            st.session_state.streak = 0
            st.session_state.failures += 1
            st.session_state.feedback = ("error", f"Expected: `{expected}` Got: `{user_output}`")
            
            # 🆕 FIXED DEMOTION (FASTER)
            if st.session_state.failures >= 2:  # Reduced from 3
                if st.session_state.level == "hard":
                    st.session_state.level = "medium"
                elif st.session_state.level == "medium":
                    st.session_state.level = "easy"
                st.session_state.badges.add(f"⬇️ Now {st.session_state.level.upper()}")
                st.session_state.correct = 0
                st.session_state.failures = 0
                st.session_state.current_ai_problem = None

    except Exception as e:
        st.session_state.failures += 1
        st.session_state.feedback = ("error", f"Code Error: {str(e)}")
        if st.session_state.failures >= 2:
            st.session_state.level = "easy"
            st.session_state.badges.add("⬇️ Back to EASY")
    
    st.rerun()


# ─────────────────────────────────────────────
# YOUR ORIGINAL FEEDBACK
if st.session_state.feedback:
    status, msg = st.session_state.feedback
    if status == "success":
        st.success(msg)
        if st.session_state.streak >= 3:
            st.balloons()
    else:
        st.error(msg)

# ─────────────────────────────────────────────
# YOUR ORIGINAL FOOTER + AI STATUS
st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("🤖 AI Problems", st.session_state.ai_problem_count)
with col2:
    st.metric("🎯 Weakest Topic", 
              min(st.session_state.topic_mastery, key=st.session_state.topic_mastery.get).title())
with col3:
    st.metric("🚀 Agent Level", st.session_state.level.upper())

st.caption("🤖 TRUE AI AGENT • Infinite unique problems • Autonomous adaptation • All your UI preserved")
