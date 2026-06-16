import streamlit as st

def show_header():
    """Displays the app title, tagline, and a divider."""
    st.title("💼 HireMe Agent")
    st.markdown("##### Your AI-powered job search and custom cover letter assistant")
    st.markdown("---")

def show_error():
    """Displays error in session state with a Dismiss button."""
    if "error" in st.session_state and st.session_state.error:
        st.error(st.session_state.error)
        if st.button("Dismiss Error", key="dismiss_error_btn"):
            st.session_state.error = None
            st.rerun()

def show_cv_summary(cv_data: dict):
    """Displays a collapsed expander showing key CV details in a two-column layout."""
    if not cv_data:
        return

    with st.expander("📄 Confirm Extracted CV Profile", expanded=False):
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Name:** {cv_data.get('name', 'Not specified')}")
            st.markdown(f"**Email:** {cv_data.get('email', 'Not specified')}")
            st.markdown(f"**Location:** {cv_data.get('location', 'Not specified')}")
        with col2:
            skills = cv_data.get('skills', [])
            skills_str = ", ".join(skills) if isinstance(skills, list) else str(skills)
            st.markdown(f"**Top Skills:** {skills_str if skills_str else 'None found'}")

            roles = cv_data.get('preferred_roles', [])
            roles_str = ", ".join(roles) if isinstance(roles, list) else str(roles)
            st.markdown(f"**Preferred Roles:** {roles_str if roles_str else 'None found'}")
