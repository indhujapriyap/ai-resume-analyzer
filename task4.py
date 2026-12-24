import json
from task3 import ask_model
from task3 import read_file

system_prompt = """
Role:
You are a fair assistant who helps a hiring team.

Task:
Compare the candidate details with the job description and give a score.

Output format:
Return only one JSON object with these keys:
- score: a whole number from 0 to 100.
- matched_skills: a list of required skills that the candidate has.
- missing_skills: a list of required skills that the candidate does not have.
- reasoning: 2 short sentences that explain the score.

Scoring:
- Required skills: up to 70 points.
- Years of experience: up to 20 points.
- Education and strengths: up to 10 points.

Constraints:
- Use only the candidate details given.
- Never invent facts.
- Do not use name, gender, age, religion or place to decide the score.
- If the years of experience is null, give 0 points for experience.
"""

python_job = """
Job title: Python Developer
Experience: 1 year or more
Required skills: Python, FastAPI, SQL, Git, REST APIs
Work: Build and test APIs and connect them to a database.
"""

analyst_job = """
Job title: Data Analyst
Experience: 1 year or more
Required skills: SQL, Excel, Power BI, Python, Pandas
Work: Clean data, build dashboards and prepare reports.
"""

jobs = {
    "Python Developer": python_job,
    "Data Analyst": analyst_job
}


def get_match(candidate, job, system_prompt):
    candidate_text = json.dumps(candidate)
    message = "Candidate:\n" + candidate_text + "\n\nJob description:\n" + job
    response = ask_model(system_prompt, message)
    match = json.loads(response.text)
    return match


def get_average(row):
    return row["average"]


def write_line(file, line):
    print(line)
    file.write(line + "\n")


results_text = read_file("results.json")
candidates = json.loads(results_text)

all_matches = {}

for job_name in jobs:
    job = jobs[job_name]
    rows = []

    for resume_name in candidates:
        candidate = candidates[resume_name]
        print("Checking", resume_name, "with", job_name)

        first = get_match(candidate, job, system_prompt)
        second = get_match(candidate, job, system_prompt)

        row = {}
        row["resume"] = resume_name
        row["name"] = candidate["candidate_name"]
        row["score_1"] = first["score"]
        row["score_2"] = second["score"]
        row["average"] = (first["score"] + second["score"]) / 2
        row["matched_skills"] = first["matched_skills"]
        row["missing_skills"] = first["missing_skills"]
        row["reasoning"] = first["reasoning"]
        rows.append(row)

    rows.sort(key=get_average, reverse=True)
    all_matches[job_name] = rows

file = open("matches.json", "w", encoding="utf-8")
json.dump(all_matches, file, indent=2)
file.close()

file = open("ranking_table.txt", "w", encoding="utf-8")

for job_name in jobs:
    write_line(file, "")
    write_line(file, job_name)
    write_line(file, "Rank | Name | Run 1 | Run 2 | Average | Same score")
    rank = 1

    for row in all_matches[job_name]:
        if row["score_1"] == row["score_2"]:
            same = "yes"
        else:
            same = "no"

        name = row["name"]
        score_1 = row["score_1"]
        score_2 = row["score_2"]
        average = row["average"]
        write_line(file, f"{rank} | {name} | {score_1} | {score_2} | {average} | {same}")
        rank = rank + 1

file.close()