import streamlit as st
from PyPDF2 import PdfReader
import time
# 1. UI: Setup the page config
st.set_page_config(page_title="AI Resume Screener", page_icon="📄", layout="wide")

# Remove API key from sidebar
st.sidebar.title("Settings")
st.sidebar.info("Using Dynamic Mock Logic (Keyword Matching) instead of an external API.")

# 8. Evaluation History: Store results in st.session_state
if "history" not in st.session_state:
    st.session_state.history = []

# 9. UX Features: Sample data text
if "sample_jd" not in st.session_state:
    st.session_state.sample_jd = ""
    st.session_state.sample_resume = ""

# Sample data button in sidebar
if st.sidebar.button("Load Sample Data"):
    st.session_state.sample_jd = """Looking for a Python Developer with 3+ years of experience.
Must know Streamlit, OpenAI API, and have good communication skills."""
    st.session_state.sample_resume = """Software Developer with 4 years working in Python.
Built several dashboards using Streamlit and integrated OpenAI for text summarization.
Strong problem-solving skills."""

# Main App title
st.title("📄 AI-Powered Resume Screener")
st.markdown("Upload a resume and compare it against a job description using AI.")

# 2. Inputs: Layout with columns
col1, col2 = st.columns(2)

with col1:
    st.subheader("Job Description")
    jd_input = st.text_area("Paste Job Description (JD) here:", height=250, value=st.session_state.sample_jd)

with col2:
    st.subheader("Candidate Resume")
    resume_text_input = st.text_area("Paste resume text (optional if PDF uploaded):", height=150, value=st.session_state.sample_resume)
    st.caption("Supports PDF resume upload for real-world usage")
    uploaded_file = st.file_uploader("Upload PDF Resume", type=["pdf"])

# Function to extract text from PDF
def extract_pdf_text(file):
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted + "\n"
    return text

def get_mock_result(jd, resume):
    time.sleep(1.5) # Simulate API delay
    jd_lower = jd.lower()
    resume_lower = resume.lower()

    score = 50
    strengths = []
    gaps = []

    # Simple keyword matching logic
    if "python" in jd_lower:
        if "python" in resume_lower:
            score += 15
            strengths.append("Strong Python experience")
        else:
            gaps.append("Missing Python experience")
            
    if "streamlit" in jd_lower:
        if "streamlit" in resume_lower:
            score += 15
            strengths.append("Familiar with Streamlit framework")
        else:
            gaps.append("Lacks Streamlit knowledge")
            
    if "api" in jd_lower:
        if "api" in resume_lower:
            score += 10
            strengths.append("API development/integration skills")
        else:
            gaps.append("No API experience mentioned")
            
    if "machine learning" in jd_lower:
        if "machine learning" in resume_lower:
            score += 10
            strengths.append("Machine Learning capabilities")
        else:
            gaps.append("Missing Machine Learning background")

    # Fallbacks if lists are empty
    if not strengths:
        strengths.append("General technical background")
    if not gaps:
        gaps.append("No major gaps identified")

    # Format lists
    strengths_str = "\n".join([f"- {s}" for s in strengths])
    gaps_str = "\n".join([f"- {g}" for g in gaps])

    # Cap score
    score = min(score, 95)

    if score >= 75:
        recommendation = "Strong Fit"
        confidence = "High"
    elif score >= 50:
        recommendation = "Moderate Fit"
        confidence = "Medium"
    else:
        recommendation = "Not Fit"
        confidence = "Low"

    return f"""
Score: {score}
Strengths:
{strengths_str}
Gaps:
{gaps_str}
Recommendation: {recommendation}
Confidence: {confidence}
Reason: Candidate skills dynamically matched against job description based on keyword overlap.
"""

# Evaluation Function (Using Dynamic Mock)
def evaluate_candidate(jd, resume):
    return get_mock_result(jd, resume)

# Parse AI Response
def parse_ai_response(text):
    data = {
        "score": "N/A",
        "strengths": [],
        "gaps": [],
        "recommendation": "N/A",
        "confidence": "N/A",
        "reason": "N/A"
    }
    
    lines = text.strip().split("\n")
    current_section = None
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        if line.startswith("Score:"):
            data["score"] = line.replace("Score:", "").strip()
            current_section = None
        elif line.startswith("Strengths:"):
            current_section = "strengths"
        elif line.startswith("Gaps:"):
            current_section = "gaps"
        elif line.startswith("Recommendation:"):
            data["recommendation"] = line.replace("Recommendation:", "").strip()
            current_section = None
        elif line.startswith("Confidence:"):
            data["confidence"] = line.replace("Confidence:", "").strip()
            current_section = None
        elif line.startswith("Reason:"):
            data["reason"] = line.replace("Reason:", "").strip()
            current_section = "reason"
        elif line.startswith("-") or line.startswith("*"):
            clean_line = line[1:].strip()
            # Handle potential markdown bolding or extra spaces from Gemini
            clean_line = clean_line.replace('**', '').strip()
            if current_section == "strengths":
                data["strengths"].append(clean_line)
            elif current_section == "gaps":
                data["gaps"].append(clean_line)
        elif current_section == "reason":
            data["reason"] += " " + line
            
    return data

st.markdown("---")

# 4. Output: Action Button
if st.button("Evaluate Candidate", type="primary", use_container_width=True):
    if not jd_input:
        st.warning("⚠️ Please provide a Job Description.")
    else:
        if uploaded_file:
            resume_content = extract_pdf_text(uploaded_file)
        else:
            resume_content = resume_text_input
            
        if not resume_content:
            st.warning("⚠️ Please provide either a pasted resume or upload a PDF.")
        else:
            with st.spinner("Analyzing candidate profile using Dynamic Keyword Mock..."):
                raw_result = evaluate_candidate(jd_input, resume_content)
                
            if raw_result:
                parsed_res = parse_ai_response(raw_result)
                
                candidate_name = uploaded_file.name if uploaded_file else "Pasted Text Resume"
                st.session_state.history.append({
                    "name": candidate_name,
                    "score": parsed_res["score"],
                    "recommendation": parsed_res["recommendation"]
                })
                
                st.subheader("📊 Evaluation Result")
                
                score_col, rec_col = st.columns(2)
                score_col.metric("Match Score", f"{parsed_res['score']}/100")
                rec_col.metric("Recommendation", parsed_res["recommendation"])
                
                st.info(f"**Confidence Level:** {parsed_res['confidence']}")
                
                s_col, g_col = st.columns(2)
                with s_col:
                    st.success("✅ Key Strengths")
                    for s in parsed_res["strengths"]:
                        st.write(f"- {s}")
                with g_col:
                    st.error("⚠️ Key Gaps")
                    for g in parsed_res["gaps"]:
                        st.write(f"- {g}")
                        
                st.markdown("### 💡 Reason")
                st.write(parsed_res["reason"])

# Sidebar History
st.sidebar.markdown("---")
st.sidebar.subheader("Past Evaluations")
if not st.session_state.history:
    st.sidebar.write("No evaluations yet.")
else:
    for item in reversed(st.session_state.history):
        st.sidebar.markdown(f"**{item['name']}**")
        st.sidebar.markdown(f"Score: {item['score']} | {item['recommendation']}")
        st.sidebar.caption("---")
