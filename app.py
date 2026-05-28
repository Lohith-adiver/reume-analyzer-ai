import streamlit as st
from groq import Groq
import os
from dotenv import load_dotenv
from utils.pdf_reader import extract_text_from_pdf
from utils.prompts import get_resume_prompt, get_chat_system_prompt
from utils.parser import parse_llm_response

# Load environment variables
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

st.set_page_config(page_title="ResumePilot AI", page_icon="🚀", layout="wide")

# Initialize session state
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None
if "resume_text" not in st.session_state:
    st.session_state.resume_text = None
if "job_description" not in st.session_state:
    st.session_state.job_description = ""
if "messages" not in st.session_state:
    st.session_state.messages = []

# Custom CSS for premium UI
st.markdown("""
<style>
    .roast-card {
        background-color: #1E1E1E;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #FF4B4B;
        margin-top: 10px;
        margin-bottom: 20px;
    }
    .simulation-card {
        background-color: #1E293B;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #3B82F6;
        margin-top: 10px;
        margin-bottom: 20px;
        font-style: italic;
    }
    .keyword-badge {
        background-color: #2D2D2D;
        color: #FFA500;
        padding: 5px 12px;
        border-radius: 15px;
        margin-right: 8px;
        margin-bottom: 8px;
        display: inline-block;
        font-size: 14px;
        border: 1px solid #FFA500;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("🚀 ResumePilot AI")
    st.markdown("Your API key is securely loaded from the `.env` file.")
    st.markdown("---")
    st.markdown("Built with ❤️ using Streamlit & Groq")
    if st.button("🔄 Reset Session"):
        st.session_state.analysis_result = None
        st.session_state.resume_text = None
        st.session_state.messages = []
        st.rerun()

st.title("📊 ATS Optimizer & Resume Roaster")
st.markdown("Upload your resume and optionally paste a job description to get a brutal roast and an industry-grade ATS analysis.")

col1, col2 = st.columns([1, 1])

with col1:
    uploaded_file = st.file_uploader("1. Upload your resume (PDF)", type=["pdf"])

with col2:
    job_desc_input = st.text_area("2. Paste Job Description (Optional)", height=150, placeholder="Paste the job requirements here to see how well you match...")

if st.button("Analyze Resume", use_container_width=True, type="primary"):
    if not api_key:
        st.error("⚠️ Please add your GROQ_API_KEY to the `.env` file!")
    elif uploaded_file is None:
        st.warning("⚠️ Please upload a resume first.")
    else:
        with st.spinner("Extracting text and analyzing (this might hurt a bit)..."):
            try:
                resume_text = extract_text_from_pdf(uploaded_file)
                
                if not resume_text.strip():
                    st.error("Could not extract any text from the PDF.")
                else:
                    client = Groq(api_key=api_key)
                    prompt = get_resume_prompt(resume_text, job_desc_input)
                    
                    chat_completion = client.chat.completions.create(
                        messages=[
                            {"role": "system", "content": "You are a senior recruiter. Always respond in valid JSON format."},
                            {"role": "user", "content": prompt}
                        ],
                        model="llama-3.3-70b-versatile",
                        response_format={"type": "json_object"}
                    )
                    
                    response_text = chat_completion.choices[0].message.content
                    result = parse_llm_response(response_text)
                    
                    if result:
                        st.session_state.analysis_result = result
                        st.session_state.resume_text = resume_text
                        st.session_state.job_description = job_desc_input
                        st.session_state.messages = [] # Reset chat
                        st.success("Analysis Complete!")
                    else:
                        st.error("The AI returned a malformed response. Please try again.")
                        
            except Exception as e:
                st.error(f"An error occurred: {e}")

# --- DISPLAY ANALYSIS DASHBOARD ---
if st.session_state.analysis_result:
    result = st.session_state.analysis_result
    st.markdown("---")
    
    # Recruiter Simulation
    sim = result.get('recruiter_simulation', '')
    if sim:
        st.markdown("### 👔 15-Second Recruiter Verdict")
        st.markdown(f"<div class='simulation-card'>\"{sim}\"</div>", unsafe_allow_html=True)
    
    # Top Section: Overall Score and Roast
    rcol1, rcol2 = st.columns([1, 2])
    with rcol1:
        st.markdown("### Overall ATS Score")
        score = result.get('overall_score', 0)
        st.metric(label="Match", value=f"{score}/100")
        st.progress(score / 100)
        
    with rcol2:
        st.markdown("### 🔥 The Roast")
        st.markdown("<div class='roast-card'>" + result.get('roast', '') + "</div>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Middle Section: Breakdown & Sections
    bcol1, bcol2 = st.columns(2)
    with bcol1:
        st.subheader("📈 Score Breakdown")
        breakdown = result.get('score_breakdown', {})
        for key, val in breakdown.items():
            title = key.replace("_", " ").title()
            st.markdown(f"**{title}**: {val}")
            
    with bcol2:
        st.subheader("📑 Section Analysis")
        sections = result.get('section_analysis', {})
        for key, val in sections.items():
            st.markdown(f"- **{key}**: {val}")
    
    st.markdown("---")
    
    # Keywords Section
    st.subheader("🎯 Missing Keywords (Crucial for ATS)")
    keywords = result.get('missing_keywords', [])
    if keywords:
        kw_html = "".join([f"<span class='keyword-badge'>{kw}</span>" for kw in keywords])
        st.markdown(kw_html, unsafe_allow_html=True)
    else:
        st.success("You hit all the major keywords!")
        
    st.markdown("---")
    
    # Strengths & Weaknesses
    scol1, scol2 = st.columns(2)
    with scol1:
        st.subheader("💪 Strengths")
        for s in result.get('strengths', []):
            st.markdown(f"✅ {s}")
            
    with scol2:
        st.subheader("⚠️ Weaknesses")
        for w in result.get('weaknesses', []):
            st.markdown(f"❌ {w}")
            
    st.markdown("---")
    
    # Improved Bullets
    st.subheader("💡 Suggested Bullet Points")
    st.info("Try replacing your weak bullets with these metric-driven achievements:")
    for bullet in result.get('improved_bullets', []):
        st.markdown(f"✨ {bullet}")
        
    st.markdown("---")
    
    # --- INTERACTIVE CHAT ---
    st.header("💬 AI Career Coach Chat")
    st.markdown("Ask follow-up questions to your AI recruiter about how to improve your resume.")
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    if chat_input := st.chat_input("Ask how to improve your ML projects..."):
        st.session_state.messages.append({"role": "user", "content": chat_input})
        with st.chat_message("user"):
            st.markdown(chat_input)

        with st.chat_message("assistant"):
            try:
                client = Groq(api_key=api_key)
                
                # Build context for the AI
                system_prompt = get_chat_system_prompt(st.session_state.resume_text, st.session_state.job_description)
                
                api_messages = [{"role": "system", "content": system_prompt}]
                # Add history
                for m in st.session_state.messages:
                    api_messages.append({"role": m["role"], "content": m["content"]})
                
                stream = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=api_messages,
                    stream=True,
                )
                
                # Helper to stream Groq response properly
                def generate():
                    for chunk in stream:
                        if chunk.choices[0].delta.content is not None:
                            yield chunk.choices[0].delta.content
                            
                response = st.write_stream(generate())
                st.session_state.messages.append({"role": "assistant", "content": response})
                
            except Exception as e:
                st.error(f"Chat Error: {e}")
