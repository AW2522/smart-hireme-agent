import streamlit as st
from src.ui.components import show_header, show_error, show_cv_summary
from src.parsers import ingest_cv
from src.agents import run_agent

def upload_page():
    """Renders the CV upload page, search criteria inputs, and runs the agent."""
    show_header()
    show_error()

    # File uploader
    uploaded_file = st.file_uploader("Upload your CV/Resume (PDF or DOCX)", type=["pdf", "docx"])

    if uploaded_file is not None:
        if st.session_state.last_file != uploaded_file.name:
            st.session_state.last_file = uploaded_file.name
            try:
                with st.spinner("Extracting and parsing CV text..."):
                    parsed_cv = ingest_cv(uploaded_file)
                    st.session_state.cv_data = parsed_cv
                    st.session_state.error = None
            except Exception as e:
                st.session_state.error = f"Failed to parse CV: {str(e)}"
                st.session_state.cv_data = None
            st.rerun()
    else:
        if st.session_state.last_file is not None:
            st.session_state.last_file = None
            st.session_state.cv_data = None
            st.rerun()

    # Show CV summary if loaded
    if st.session_state.cv_data:
        show_cv_summary(st.session_state.cv_data)

    st.markdown("### Search Preferences")

    # Columns for inputs
    col1, col2 = st.columns(2)
    with col1:
        location_input = st.text_input(
            "Job Location",
            value=st.session_state.location,
            placeholder="e.g. London, Remote"
        )
        st.session_state.location = location_input.strip()
    with col2:
        count_input = st.selectbox(
            "Number of Jobs to Search",
            options=[3, 5, 10],
            index=[3, 5, 10].index(st.session_state.count) if st.session_state.count in [3, 5, 10] else 0
        )
        st.session_state.count = count_input

    # Logic to disable button
    cv_loaded = st.session_state.cv_data is not None
    location_filled = bool(st.session_state.location)
    button_disabled = not (cv_loaded and location_filled)

    # Action button
    st.markdown("<br>", unsafe_allow_html=True)
    find_button = st.button(
        "Find Jobs and Generate Cover Letters",
        disabled=button_disabled,
        use_container_width=True,
        type="primary"
    )

    if button_disabled:
        missing_requirements = []
        if not cv_loaded:
            missing_requirements.append("upload your CV")
        if not location_filled:
            missing_requirements.append("enter a job location")
        st.caption(f"⚠️ To proceed, please: {', and '.join(missing_requirements)}.")

    if find_button:
        with st.spinner("The AI Agent is searching jobs, scraping details, and drafting cover letters. This will take 30 to 60 seconds..."):
            try:
                results = run_agent(st.session_state.location, st.session_state.count)
                st.session_state.results = results
                st.session_state.stage = "results"
                st.session_state.error = None
                st.rerun()
            except Exception as e:
                st.session_state.error = f"Agent Execution Error: {str(e)}"
                st.rerun()
