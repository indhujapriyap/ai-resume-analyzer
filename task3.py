import os
import json
import time
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, Field, ValidationError

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)


messy_resume = """
RESUME!!!   ravi   KUMAR
ph - none      mail ravi.kumar@example.com


work exp : 70 years 
Company -  Maple   Traders ( accounts   assistant )

skils :  excel,,TALLY , , ms word
did billing + stock entry daily

study -- B.Com   Lakeview College   2019
"""

empty_resume = ""


class ResumeData(BaseModel):
    candidate_name: str | None
    skills: list[str] = Field(min_length=1)
    years_of_experience: float | None = Field(ge=0, le=50)
    education: list[str]
    strengths: list[str]
    gaps: list[str]


def read_file(path):
    file = open(path, "r", encoding="utf-8")
    text = file.read()
    file.close()
    return text


def write_log(line):
    print(line)
    file = open("attempts_log.txt", "a", encoding="utf-8")
    file.write(line + "\n")
    file.close()


def ask_model(system_prompt, message):
    for number in range(5):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=message,
                config={
                    "system_instruction": system_prompt,
                    "response_mime_type": "application/json",
                    "temperature": 0
                }
            )
            time.sleep(5)
            return response
        except Exception as error:
            print("Gemini error:", error)
            print("Waiting 30 seconds")
            time.sleep(30)

    raise RuntimeError("Gemini did not answer. Try again later.")


def get_resume_data(resume_text, system_prompt):
    first_message = "Resume:\n" + resume_text
    message = first_message
    error_text = ""

    for attempt in range(1, 4):
        response = ask_model(system_prompt, message)
        answer = response.text or ""
        tokens = response.usage_metadata.total_token_count

        try:
            data = ResumeData.model_validate_json(answer)
            write_log(f"Attempt {attempt}: success, {tokens} tokens")
            return {"status": "success", "data": data.model_dump()}
        except ValidationError as error:
            error_text = ""
            for item in error.errors():
                field = item["loc"]
                reason = item["msg"]
                error_text = error_text + f"{field}: {reason}. "
            write_log(f"Attempt {attempt}: validation error {error_text}, {tokens} tokens")

        message = first_message
        message = message + "\n\nYour last answer:\n" + answer
        message = message + "\n\nThis answer has an error:\n" + error_text
        message = message + "\nCorrect it using only the resume. Never invent facts."
        message = message + "\nIf the resume has no skills, keep skills as an empty list []."
        message = message + "\nDo not write words like None provided or Not available as a skill."

    return {"status": "failed", "attempts": 3, "error": error_text}


if __name__ == "__main__":
    prompt = read_file("prompt_v1.txt")
    schema = read_file("schema.json")
    system_prompt = prompt + "\nSchema:\n" + schema

    write_log("Messy resume")
    result = get_resume_data(messy_resume, system_prompt)
    print(json.dumps(result, indent=2))

    write_log("Empty resume")
    result = get_resume_data(empty_resume, system_prompt)
    print(json.dumps(result, indent=2))