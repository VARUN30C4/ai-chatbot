import streamlit as st
from google import genai
from pypdf import PdfReader
from dotenv import load_dotenv
import os

# =====================================
# LOAD ENV VARIABLES
# =====================================
load_dotenv()

# =====================================
# GEMINI CONFIG
# =====================================
client = genai.Client(
    api_key=os.getenv("GOOGLE_API_KEY")
)

# =====================================
# PAGE CONFIG
# =====================================
st.set_page_config(
    page_title="AI Career Assistant",
    page_icon="🚀",
    layout="wide"
)

# =====================================
# HEADER
# =====================================
st.title("🚀 AI Career Assistant")

st.markdown("""
Get career guidance, resume feedback,
project suggestions, and internship advice.
""")

# =====================================
# CLEAR CHAT BUTTON
# =====================================
if "messages" not in st.session_state:
    st.session_state.messages = []

col1, col2 = st.columns([8, 1])

with col2:
    if st.button("🗑️ Clear"):
        st.session_state.messages = []
        st.rerun()

# =====================================
# TABS
# =====================================
tab1, tab2 = st.tabs(
    ["💬 AI Chat", "📄 Resume Analyzer"]
)

# =====================================
# AI CHAT TAB
# =====================================
with tab1:

    st.subheader("💬 AI Career Mentor")

    chat_text = "\n".join(
        [
            f"{m['role']}: {m['content']}"
            for m in st.session_state.messages
        ]
    )

    st.download_button(
        "📥 Download Chat",
        chat_text,
        "chat_history.txt"
    )

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    prompt = st.chat_input(
        "Ask about AI, Data Science, internships..."
    )

    if prompt:

        st.session_state.messages.append(
            {
                "role": "user",
                "content": prompt
            }
        )

        with st.chat_message("user"):
            st.write(prompt)

        system_prompt = """
You are an expert AI Career Mentor.

Help students with:
- AI
- Machine Learning
- Data Science
- Internships
- Resume Building
- Coding Projects
- Interview Preparation
- LinkedIn Optimization

Give practical and detailed advice.
"""

        full_prompt = (
            system_prompt +
            "\n\nUser Question:\n" +
            prompt
        )

        with st.chat_message("assistant"):

            with st.spinner("🤔 Thinking..."):

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=full_prompt
                )

                answer = response.text

                st.write(answer)

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": answer
            }
        )

# =====================================
# RESUME ANALYZER TAB
# =====================================
with tab2:

    st.subheader("📄 Resume Analyzer")

    uploaded_file = st.file_uploader(
        "Upload Resume PDF",
        type=["pdf"]
    )

    if uploaded_file:

        st.success(
            f"✅ Uploaded: {uploaded_file.name}"
        )

        if st.button("🚀 Analyze Resume"):

            pdf = PdfReader(uploaded_file)

            resume_text = ""

            for page in pdf.pages:

                text = page.extract_text()

                if text:
                    resume_text += text

            with st.spinner(
                "Analyzing Resume..."
            ):

                analysis_prompt = f"""
You are an ATS Resume Expert.

Analyze this resume and provide:

1. ATS Score out of 100
2. Strengths
3. Weaknesses
4. Missing Skills
5. Project Suggestions
6. Internship Suggestions
7. Resume Improvements
8. Career Roadmap

Resume:

{resume_text}
"""

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=analysis_prompt
                )

                report = response.text

            st.success(
                "✅ Analysis Completed!"
            )

            st.subheader(
                "📊 Resume Analysis Report"
            )

            st.write(report)

            st.download_button(
                label="📥 Download Report",
                data=report,
                file_name="resume_analysis.txt",
                mime="text/plain"
            )

            st.balloons()

# =====================================
# FOOTER
# =====================================
st.markdown("---")
st.caption(
    "Built with ❤️ using Streamlit + Gemini 2.5 Flash"
)