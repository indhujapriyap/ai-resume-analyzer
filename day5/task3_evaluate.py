import os
import time
import pymupdf
import task2

resume_folder = "../resumes"
job = "Python Developer. Skills: Python, FastAPI, SQL, Git, REST APIs"

golden_set = {
    "resume_01.pdf": {
        "name": "Priya Raman",
        "years": 3,
        "skills": ["Python", "SQL", "Power BI", "Excel", "Pandas"]
    },
    "resume_02.pdf": {
        "name": "Arjun Mehta",
        "years": 5,
        "skills": ["Java", "Spring Boot", "MySQL", "Docker", "Git", "REST APIs"]
    },
    "resume_03.pdf": {
        "name": "Sneha Iyer",
        "years": None,
        "skills": ["Python", "NumPy", "Pandas", "Scikit-learn"]
    },
    "resume_04.pdf": {
        "name": "Rahul Verma",
        "years": 4,
        "skills": ["SEO", "Google Ads", "Email Marketing", "Canva"]
    },
    "resume_05.pdf": {
        "name": "Fatima Sheikh",
        "years": 2,
        "skills": ["Selenium", "Python", "Postman", "Jira"]
    },
    "resume_06.pdf": {
        "name": "Karthik Subramanian",
        "years": None,
        "skills": ["AutoCAD", "SolidWorks", "MS Excel"]
    },
    "resume_07.txt": {
        "name": "Divya Nair",
        "years": 6,
        "skills": ["Recruitment", "Payroll", "MS Excel", "Communication"]
    },
    "resume_08.txt": {
        "name": "Manoj Das",
        "years": 1,
        "skills": ["Python", "FastAPI", "PostgreSQL", "Git"]
    }
}

old_prompt = task2.system_prompt

new_rules = """
Rules for skills:
- Take skills only from the SKILLS section of the resume.
- Write each skill exactly as it is written there.
- Do not add skills from the summary, experience or projects.
- Do not leave out any skill from the SKILLS section.
"""

new_prompt = old_prompt + new_rules


def read_resume(file_name):
    path = os.path.join(resume_folder, file_name)

    if file_name.endswith(".txt"):
        file = open(path, "r", encoding="utf-8")
        text = file.read()
        file.close()
        return text

    text = ""
    document = pymupdf.open(path)
    for page in document:
        text = text + page.get_text()
    document.close()
    return text


def get_result(text):
    message = "Resume:\n" + text + "\n\nJob description:\n" + job

    for number in range(5):
        try:
            analysis, usage = task2.ask_model(message, "evaluate")
            time.sleep(5)
            return analysis
        except Exception as error:
            print("Error:", error)
            print("Waiting 30 seconds")
            time.sleep(30)

    raise RuntimeError("Gemini did not answer. Try again later.")


def make_small(skills):
    small_skills = []
    for skill in skills:
        small_skills.append(skill.lower().strip())
    return small_skills


def write_line(line):
    print(line)
    file = open("evaluation_result.txt", "a", encoding="utf-8")
    file.write(line + "\n")
    file.close()


def evaluate(title, prompt):
    task2.system_prompt = prompt
    write_line(title)

    correct = 0
    extra = 0
    missed = 0
    correct_fields = 0
    total_fields = 0
    total_difference = 0

    for file_name in golden_set:
        expected = golden_set[file_name]
        text = read_resume(file_name)
        first = get_result(text)
        second = get_result(text)

        expected_skills = make_small(expected["skills"])
        found_skills = make_small(first.skills)

        for skill in found_skills:
            if skill in expected_skills:
                correct = correct + 1
            else:
                extra = extra + 1
                write_line(f"{file_name}: extra skill - {skill}")

        for skill in expected_skills:
            if skill not in found_skills:
                missed = missed + 1
                write_line(f"{file_name}: missed skill - {skill}")

        if first.candidate_name == expected["name"]:
            correct_fields = correct_fields + 1
        else:
            write_line(f"{file_name}: wrong name - {first.candidate_name}")

        if first.years_of_experience == expected["years"]:
            correct_fields = correct_fields + 1
        else:
            write_line(f"{file_name}: wrong years - {first.years_of_experience}")

        total_fields = total_fields + 2
        difference = abs(first.score - second.score)
        total_difference = total_difference + difference
        print("Finished", file_name)

    precision = correct / (correct + extra)
    recall = correct / (correct + missed)
    accuracy = correct_fields / total_fields
    average_difference = total_difference / len(golden_set)

    write_line(f"Skill precision: {precision:.2f}")
    write_line(f"Skill recall: {recall:.2f}")
    write_line(f"Name and years accuracy: {accuracy:.2f}")
    write_line(f"Average score difference: {average_difference:.2f}")
    write_line("")


evaluate("Before prompt fix", old_prompt)
evaluate("After prompt fix", new_prompt)