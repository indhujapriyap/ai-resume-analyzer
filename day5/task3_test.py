import json
from unittest.mock import Mock
from fastapi.testclient import TestClient
import task2

test_client = TestClient(task2.app)

good_answer = {
    "candidate_name": "Priya Raman",
    "skills": ["Python", "SQL"],
    "years_of_experience": 3,
    "education": ["BSc Computer Science"],
    "score": 78,
    "matched_skills": ["Python"],
    "missing_skills": ["FastAPI"],
    "reasoning": "Good Python skills. FastAPI is missing."
}


def make_reply(text):
    reply = Mock()
    reply.text = text
    reply.usage_metadata.prompt_token_count = 500
    reply.usage_metadata.total_token_count = 700
    return reply


def use_fake_llm(monkeypatch, replies):
    fake_client = Mock()
    fake_client.models.generate_content.side_effect = replies
    monkeypatch.setattr(task2, "client", fake_client)
    monkeypatch.setattr(task2.time, "sleep", Mock())
    return fake_client


def send_file(file_name, content):
    files = {"resume_file": (file_name, content)}
    data = {"job_description": "Python Developer"}
    return test_client.post("/analyze", files=files, data=data)


def test_success(monkeypatch):
    good_reply = make_reply(json.dumps(good_answer))
    use_fake_llm(monkeypatch, [good_reply])

    response = send_file("resume.txt", b"Priya Raman, Python, SQL")
    result = response.json()

    assert response.status_code == 200
    assert result["candidate_name"] == "Priya Raman"
    assert result["score"] == 78


def test_invalid_json_then_success(monkeypatch):
    bad_reply = make_reply("this is not json")
    good_reply = make_reply(json.dumps(good_answer))
    fake_client = use_fake_llm(monkeypatch, [bad_reply, good_reply])

    response = send_file("resume.txt", b"Priya Raman, Python, SQL")

    assert response.status_code == 200
    assert fake_client.models.generate_content.call_count == 2


def test_empty_file(monkeypatch):
    fake_client = use_fake_llm(monkeypatch, [])

    response = send_file("empty.txt", b"")

    assert response.status_code == 422
    assert fake_client.models.generate_content.call_count == 0


def test_wrong_type(monkeypatch):
    fake_client = use_fake_llm(monkeypatch, [])

    response = send_file("photo.png", b"some data")

    assert response.status_code == 415
    assert fake_client.models.generate_content.call_count == 0