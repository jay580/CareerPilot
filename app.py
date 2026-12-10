import streamlit as st

st.set_page_config(page_title="CareerPilot", page_icon="💼")
st.title("CareerPilot")
st.write("Upload a resume to explore tailored job matches and career advice.")

resume = st.file_uploader("Resume or portfolio (PDF)", type=["pdf"])
if resume is not None:
    st.info("Resume parsing and job search will be available when the workflow is implemented.")
