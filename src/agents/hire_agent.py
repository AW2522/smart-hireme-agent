import json
import re
from openai import OpenAI
from src.config import settings
from src.memory import cv_store
from src.tools import TOOL_DEFINITIONS, execute_tool

def run_agent(location: str, count: int) -> list:
    """
    Main agent loop that coordinates searching for jobs, scraping descriptions,
    and generating tailored cover letters based on the loaded CV profile.
    """
    # 1. Load CV
    cv = cv_store.get_cv()
    if not cv:
        raise ValueError("No CV has been loaded yet. Please upload a CV first.")

    # 2. System prompt
    system_prompt = (
        "You are a helpful job hunting assistant. You must always follow this exact sequence:\n"
        "1. Look at the candidate's preferred roles and skills and pick ONE single concise job title that best represents them.\n"
        "   This will be used as the search query. The query must be short and specific, exactly how a job title appears on a job board.\n"
        "   Good examples: 'AI Engineer', 'Data Analyst', 'Backend Developer'\n"
        "   Bad examples: 'AI Engineer, Software Engineer, Backend Developer' or 'experienced python developer with ml skills'\n"
        "   This is a hard rule. Never pass multiple roles or a long string as the search query.\n"
        "2. Call search_jobs once using that single concise job title as the query and the location and count provided by the user.\n"
        "3. Pick the top 3 jobs from the results.\n"
        "4. Call scrape_job_details (also known as fetch_job_details) for each of those 3 jobs.\n"
        "5. Write a tailored cover letter for each job after fetching details.\n\n"
        "Cover Letter Rules:\n"
        "- Address the specific company and job title by name.\n"
        "- Only use skills and experience actually present in the CV.\n"
        "- Write exactly 3 paragraphs: opening, value pitch, closing.\n"
        "- Use a professional but warm tone.\n"
        "- Never fabricate anything not in the CV.\n"
        "- Never use generic filler phrases like 'I am writing to apply'.\n\n"
        "Final Response:\n"
        "Return your final response as a raw JSON array only, with no markdown formatting (do not wrap in ```json or ```), "
        "and no explanations. The JSON array must contain objects with these exact keys:\n"
        "job_title, company, location, salary, job_url, cover_letter"
    )

    # 3. User message
    user_message_content = (
        f"Candidate CV Profile:\n"
        f"Name: {cv.get('name', 'Candidate')}\n"
        f"Summary: {cv.get('summary', '')}\n"
        f"Skills: {', '.join(cv.get('skills', [])) if isinstance(cv.get('skills'), list) else cv.get('skills', '')}\n"
        f"Preferred Roles: {', '.join(cv.get('preferred_roles', [])) if isinstance(cv.get('preferred_roles'), list) else cv.get('preferred_roles', '')}\n"
        f"Experience: {json.dumps(cv.get('experience', []))}\n"
        f"Education: {json.dumps(cv.get('education', []))}\n\n"
        f"Search Criteria:\n"
        f"Location: {location}\n"
        f"Result Count: {count}\n\n"
        f"Please begin by picking one concise search query and calling search_jobs immediately."
    )

    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message_content}
    ]

    max_iterations = 15
    for iteration in range(max_iterations):
        print(f"Agent Loop: Iteration {iteration + 1}")

        # Call GPT-4o
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            tools=TOOL_DEFINITIONS,
            tool_choice="auto",
            temperature=0.3
        )

        message = response.choices[0].message
        messages.append(message)

        # Handle tool calls
        if message.tool_calls:
            for tool_call in message.tool_calls:
                tool_name = tool_call.function.name
                tool_args = json.loads(tool_call.function.arguments)
                print(f"Agent executing tool: {tool_name} with args: {tool_args}")

                # Execute the tool
                tool_result = execute_tool(tool_name, tool_args)

                # Append tool result to messages
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": tool_name,
                    "content": tool_result
                })
            continue

        # If no tool calls, this should be the final response
        content = message.content
        if content:
            cleaned_content = re.sub(r"^```(?:json)?\s*", "", content.strip(), flags=re.IGNORECASE)
            cleaned_content = re.sub(r"\s*```$", "", cleaned_content)
            cleaned_content = cleaned_content.strip()

            try:
                parsed_data = json.loads(cleaned_content)
                print("Agent Loop: Completed successfully")
                return parsed_data
            except json.JSONDecodeError as e:
                print(f"Agent Loop Error: Failed to parse JSON. Error: {e}\nRaw Response:\n{content}")
                raise RuntimeError(f"Failed to parse final response as JSON. Raw Response: {content}") from e

    raise RuntimeError("Agent reached maximum iteration limit (15) without returning a final response.")
