# HireMe Agent

A streamlit application for finding jobs using AI and CV analysis.

## Setup

1. **Install requirements:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment variables:**
   Copy the `.env` template and fill in your details:
   - `OPENAI_API_KEY`: Your OpenAI API key.
   - `ADZUNA_APP_ID`: Your Adzuna Application ID.
   - `ADZUNA_APP_KEY`: Your Adzuna Application Key.
   - `ADZUNA_COUNTRY`: Country code for jobs (defaults to `gb`).

3. **Run the app:**
   ```bash
   streamlit run app.py
   ```
