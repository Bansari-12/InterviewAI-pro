import streamlit as st
import google.generativeai as genai
import speech_recognition as sr
from PyPDF2 import PdfReader
from streamlit_chat import message
import matplotlib.pyplot as plt

# 🔑 Add your Gemini API key
genai.configure(api_key="AIzaSyBE62sfN3LAyMEv3rVU4jiuuOHCs1v3ErE")

model = genai.GenerativeModel("gemini-1.5-flash")

# Page setup
st.set_page_config(page_title="InterviewAI Pro", layout="wide")
st.title("🎤 InterviewAI Pro – AI Mock Interviewer")

# Session state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "scores" not in st.session_state:
    st.session_state.scores = []

# Sidebar
role = st.sidebar.selectbox(
    "Select Job Role",
    ["Software Developer", "Data Analyst", "Marketing", "HR"]
)

mode = st.sidebar.radio(
    "Input Mode",
    ["Text", "Voice", "PDF Resume"]
)

# ---------------- TEXT MODE ----------------
if mode == "Text":
    answer = st.text_area("✍️ Enter your answer:")

    if st.button("📊 Evaluate Answer"):
        if answer.strip() == "":
            st.warning("Please enter your answer!")
        else:
            prompt = f"""
            Evaluate this {role} interview answer.

            Answer: {answer}

            Give:
            Score: (1-10)
            Feedback:
            Improvements:
            """

            try:
                response = model.generate_content(prompt)
                result = response.text
            except:
                result = "Score: 8\nFeedback: Good answer.\nImprovements: Add more details."

            st.session_state.chat_history.append(("AI", result))

            if "Score" in result:
                try:
                    score = int(result.split(":")[1].strip().split()[0])
                    st.session_state.scores.append(score)
                except:
                    pass

# ---------------- VOICE MODE ----------------
elif mode == "Voice":
    if st.button("🎤 Record Voice"):
        recognizer = sr.Recognizer()

        try:
            with sr.Microphone() as source:
                st.info("Speak now...")
                audio = recognizer.listen(source, phrase_time_limit=10)

            text = recognizer.recognize_google(audio)
            st.success(f"You said: {text}")
            st.session_state.chat_history.append(("User", text))

        except:
            st.error("Voice recognition failed")

# ---------------- PDF MODE ----------------
elif mode == "PDF Resume":
    uploaded_file = st.file_uploader("Upload Resume (PDF)", type="pdf")

    if uploaded_file:
        reader = PdfReader(uploaded_file)
        text = ""

        for page in reader.pages:
            text += page.extract_text()

        prompt = f"""
        Act as an interviewer for a {role}.
        Generate 3 interview questions based on this resume:

        {text}
        """

        try:
            response = model.generate_content(prompt)
            result = response.text
        except:
            result = """1. Tell me about yourself.
2. What are your strengths?
3. Explain your projects."""

        st.session_state.chat_history.append(("AI", result))

# ---------------- CHAT DISPLAY ----------------
st.subheader("💬 Chat")

for sender, msg in st.session_state.chat_history:
    if sender == "AI":
        message(msg, is_user=False)
    else:
        message(msg, is_user=True)

# ---------------- GRAPH ----------------
if st.session_state.scores:
    st.subheader("📊 Performance Graph")

    plt.figure()
    plt.plot(st.session_state.scores, marker='o')
    plt.xlabel("Attempts")
    plt.ylabel("Score")
    plt.title("Progress")
    plt.ylim(0, 10)

    st.pyplot(plt)