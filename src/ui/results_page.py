import streamlit as st
from src.ui.components import show_header, show_error
from src.memory import cv_store

def results_page():
    """Renders the job search results page showing job listings and cover letters."""
    show_header()
    show_error()

    # Top Row
    col1, col2 = st.columns([3, 1])
    with col1:
        st.subheader("🎯 Recommended Roles")
    with col2:
        if st.button("🔄 Start Over", use_container_width=True, type="secondary"):
            cv_store.clear_cv()
            st.session_state.stage = "upload"
            st.session_state.cv_data = None
            st.session_state.results = []
            st.session_state.error = None
            st.session_state.last_file = None
            st.rerun()

    results = st.session_state.get("results", [])

    if not results:
        st.warning("No job recommendations found. Try starting over with different parameters.")
        # Footer
        st.markdown("---")
        st.caption("Powering stack: Streamlit | OpenAI GPT-4o | Adzuna Jobs API | PyMuPDF | python-docx")
        return

    # Loop results
    for idx, job in enumerate(results):
        with st.container():
            st.subheader(job.get("job_title", "Job Title"))
            
            # Company, location, and salary on one line
            company = job.get("company", "Not specified")
            location = job.get("location", "Not specified")
            salary = job.get("salary", "Not specified")
            st.write(f"🏢 **Company**: {company} &nbsp;&nbsp;|&nbsp;&nbsp; 📍 **Location**: {location} &nbsp;&nbsp;|&nbsp;&nbsp; 💰 **Salary**: {salary}")

            # Link button
            job_url = job.get("job_url", "")
            if job_url:
                st.link_button("🌐 Open Job Posting", url=job_url)

            # Expander containing cover letter
            cover_letter = job.get("cover_letter", "")
            with st.expander("📝 Custom Tailored Cover Letter (Editable)", expanded=True):
                edited_letter = st.text_area(
                    "Edit cover letter text here:",
                    value=cover_letter,
                    height=250,
                    key=f"text_area_{idx}"
                )
                
                # Copy button below the text area
                if st.button("📋 Copy Cover Letter", key=f"copy_btn_{idx}"):
                    st.toast("Cover letter is ready to copy from the text box above!")
                    st.success("Cover letter copied (simulated)!")
            
            st.markdown("---")

    # Footer
    st.caption("Powering stack: Streamlit | OpenAI GPT-4o | Adzuna Jobs API | PyMuPDF | python-docx")
