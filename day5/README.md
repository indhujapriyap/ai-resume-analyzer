# AI Resume Analyzer

## Purpose
This API reads a resume and a job description. It takes out the candidate details and gives a score from 0 to 100 with a reason. It helps a hiring team, but a human makes the final decision.

## Architecture
1. The user sends a resume (PDF or TXT) and a job description.
2. FastAPI checks the file type, file size and resume length.
3. PyMuPDF reads the text from the PDF.
4. Gemini returns the details and the score as JSON.
5. Pydantic checks the JSON. If it is wrong, the API tries again, up to 3 attempts.
6. The API returns the result with token usage and estimated cost.

## Setup

python -m venv venv
venv\Scripts\activate
pip install fastapi uvicorn python-multipart pymupdf tiktoken google-genai python-dotenv pytest pytest-cov httpx

Copy .env.example to .env and write your Gemini API key in it.

## Run

cd day5
python -m uvicorn task2:app

Open http://127.0.0.1:8000/docs

## Example curl

curl -X POST http://127.0.0.1:8000/analyze -F "job_description=Python Developer. Skills: Python, FastAPI, SQL, Git" -F "resume_file=@../resumes/resume_08.txt"


## Tests and evaluation

python -m pytest task3_test.py --cov=task2
python task3_evaluate.py


| | Before prompt fix | After prompt fix |
|---|---|---|
| Skill precision | 1.00 | 1.00 |
| Skill recall | 1.00 | 1.00 |
| Name and years accuracy | 0.94 | 1.00 |
| Average score difference | 0.00 | 0.00 |

The only mistake before the fix was in resume_03. The model gave 0 years, but the resume does not mention any years, so it should be null. This mistake did not come in the second run. The new rules were about skills, so this change may be by chance. More resumes are needed to be sure.

## Limitations
- It cannot read scanned PDFs.
- The score can change a little between two runs.
- It was tested with only 8 dummy resumes in English.
- The AI can make mistakes, so the result must be checked.

## Fairness note
- The model can have bias because it learned from old data.
- The prompt tells it not to use name, gender, age, religion or place, but this does not remove all bias.
- The score must not select or reject a person by itself.
- A human should read every resume and check the reason for the score.