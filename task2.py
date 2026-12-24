import os
import json
import time
from dotenv import load_dotenv
from google import genai
from task1 import read_resume

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

file = open("prompt_v1.txt", "r", encoding="utf-8")
prompt = file.read()
file.close()

file = open("schema.json", "r", encoding="utf-8")
schema = file.read()
file.close()

system_prompt = prompt + "\nSchema:\n" + schema


def extract_details(resume_text):
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=resume_text,
        config={
            "system_instruction": system_prompt,
            "response_mime_type": "application/json",
            "temperature": 0
        }
    )
    answer = response.text
    details = json.loads(answer)
    return details


folder = "resumes"
file_names = os.listdir(folder)
file_names.sort()

all_results = {}

for file_name in file_names:
    path = os.path.join(folder, file_name)
    print(file_name)

    try:
        resume_text = read_resume(path)
        details = extract_details(resume_text)
        all_results[file_name] = details
        print(json.dumps(details, indent=2))
        time.sleep(5)
    except Exception as error:
        print(f"Error - {error}")

file = open("results.json", "w", encoding="utf-8")
json.dump(all_results, file, indent=2)
file.close()

print("Resumes finished:", len(all_results))