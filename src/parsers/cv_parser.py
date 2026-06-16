import json
import re
from openai import OpenAI
from src.config import settings
from src.parsers.cv_extractor import extract_cv_text
from src.memory import cv_store

def parse_cv_text(raw_text: str) -> dict:
    """
    Sends raw CV text to GPT-4o, instructs the model to return JSON structure,
    cleans markdown wrappers, parses into a dictionary, and logs the candidate name.
    """
    client = OpenAI(api_key=settings.OPENAI_API_KEY)

    system_prompt = (
        "You are an expert CV/resume parser. Parse the provided CV text into a JSON object.\n"
        "Do NOT wrap the response in markdown code fences, do not write ```json, do not write ```, "
        "and do not include any explanation. Return ONLY the raw JSON object.\n\n"
        "The JSON object must contain the following keys:\n"
        "- name (string)\n"
        "- email (string)\n"
        "- phone (string)\n"
        "- location (string)\n"
        "- summary (string)\n"
        "- skills (list of strings)\n"
        "- experience (list of objects, each containing: title, company, duration, description)\n"
        "- education (list of objects, each containing: degree, institution, year)\n"
        "- preferred_roles (list of strings, inferred from the CV)\n"
        "- preferred_industries (list of strings, inferred from the CV)\n"
    )

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": raw_text}
        ],
        temperature=0.0
    )

    content = response.choices[0].message.content.strip()

    # Strip code block markers if present
    cleaned_content = re.sub(r"^```(?:json)?\s*", "", content, flags=re.IGNORECASE)
    cleaned_content = re.sub(r"\s*```$", "", cleaned_content)
    cleaned_content = cleaned_content.strip()

    try:
        parsed_data = json.loads(cleaned_content)
    except json.JSONDecodeError as e:
        raise ValueError(
            f"Failed to parse GPT-4o response as JSON.\nError: {e}\nRaw Response:\n{content}"
        ) from e

    candidate_name = parsed_data.get("name", "Unknown Candidate")
    print(f"Successfully parsed CV for candidate: {candidate_name}")
    return parsed_data

def ingest_cv(uploaded_file) -> dict:
    """
    Ingests an uploaded CV file: extracts text, parses it,
    saves the result to cv_store, and returns the parsed dict.
    """
    raw_text = extract_cv_text(uploaded_file)
    parsed_data = parse_cv_text(raw_text)
    cv_store.save_cv(parsed_data)
    return parsed_data
