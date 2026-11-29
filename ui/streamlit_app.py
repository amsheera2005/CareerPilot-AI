import os
import requests
import streamlit as st

st.set_page_config(page_title="CareerPilot-AI", page_icon="🧭", layout="wide")
API = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
st.title("🧭 CareerPilot-AI")
st.caption("A practical workspace for resume insights, job tracking and career planning.")

with st.sidebar:
    st.subheader("Backend")
    st.code(API)
    if st.button("Check API"):
        try:
            st.success(requests.get(f"{API}/health", timeout=5).json())
        except requests.RequestException as exc:
            st.error(str(exc))

tab_resume, tab_jobs, tab_ask = st.tabs(["Resume", "Jobs", "Career Q&A"])

with tab_resume:
    st.subheader("Analyze your resume")
    upload = st.file_uploader("Upload PDF or TXT", type=["pdf", "txt"])
    if upload and st.button("Analyze resume"):
        try:
            response = requests.post(f"{API}/resume/analyze",
                                     files={"file": (upload.name, upload.getvalue())}, timeout=60)
            response.raise_for_status()
            result = response.json()
            st.session_state["resume_id"] = result["resume_id"]
            st.success(f"Saved resume #{result['resume_id']}")
            st.write("**Detected skills**")
            st.write(", ".join(result["skills"]) or "No known skills detected.")
            with st.expander("Extracted text preview"):
                st.text(result["text_preview"])
        except requests.RequestException as exc:
            st.error(str(exc))
    if st.session_state.get("resume_id"):
        st.info(f"Active resume ID: {st.session_state['resume_id']}")

with tab_jobs:
    st.subheader("Track opportunities")
    with st.form("job_form"):
        company = st.text_input("Company")
        role = st.text_input("Role")
        description = st.text_area("Job description")
        url = st.text_input("Job URL")
        submitted = st.form_submit_button("Save job")
    if submitted:
        try:
            r = requests.post(f"{API}/jobs", json={"company": company, "role": role,
                              "description": description, "url": url}, timeout=15)
            r.raise_for_status()
            st.success(f"Saved job #{r.json()['id']}")
        except requests.RequestException as exc:
            st.error(str(exc))
    if st.button("Refresh jobs"):
        try:
            r = requests.get(f"{API}/jobs", timeout=15)
            r.raise_for_status()
            st.session_state["jobs"] = r.json()
        except requests.RequestException as exc:
            st.error(str(exc))
    if "jobs" in st.session_state:
        st.dataframe(st.session_state["jobs"], use_container_width=True)

with tab_ask:
    st.subheader("Ask a career question")
    question = st.text_area("What would you like help with?")
    if st.button("Ask"):
        try:
            payload = {"question": question, "resume_id": st.session_state.get("resume_id")}
            r = requests.post(f"{API}/career/ask", json=payload, timeout=60)
            r.raise_for_status()
            st.write(r.json()["answer"])
            if not r.json()["llm_enabled"]:
                st.caption("Local fallback response — configure an LLM API key for generated answers.")
        except requests.RequestException as exc:
            st.error(str(exc))
