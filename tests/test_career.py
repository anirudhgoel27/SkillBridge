from unittest.mock import patch

import pytest
from django.utils import timezone

from accounts.intelligence import github_report, resume_report, similarities
from accounts.models import Opportunity, User


@pytest.mark.django_db
def test_workspace(client, monkeypatch):
    monkeypatch.delenv("SKILLBRIDGE_AI", raising=False)
    faculty = User.objects.create_user(username="teacher", role="faculty")
    student = User.objects.create_user(username="learner", role="student")
    student.projects.create(title="Django", description="Python APIs")
    item = Opportunity.objects.create(faculty=faculty, type="internship", title="Backend", description="Python",
                                      deadline=timezone.localdate(), status="published")
    Opportunity.objects.create(faculty=faculty, type="internship", title="Hidden", deadline=timezone.localdate())
    client.force_login(faculty)
    assert client.get("/career/").status_code == 403
    client.force_login(student)
    for tool in ("matches", "resume", "github", "coach"):
        response = client.post("/career/?tool=" + tool, {"target": item.pk, "value": "@bad"})
        assert response.status_code == 200
        assert b"Hidden" not in response.content
        assert b"Backend" in response.content
    url = "/career/?tool=interview"
    client.post(url, {"target": item.pk, "restart": "1"})
    for i in range(3):
        response = client.post(url, {"target": item.pk, "step": i, "value": f"Answer {i}"})
    assert b"Practice feedback" in response.content


def test_models(monkeypatch):
    monkeypatch.setenv("SKILLBRIDGE_AI", "1")
    with patch("accounts.intelligence.fetch", return_value={"embeddings": [[1, 0], [1, 0]]}):
        assert similarities("x", ["y"])[0] == [100]
    with patch("accounts.intelligence.fetch", side_effect=OSError):
        assert similarities("Python", ["Python"])[0] == [100]
    monkeypatch.delenv("SKILLBRIDGE_AI")
    with patch("accounts.intelligence.fetch", return_value=[
        {"name": "web", "language": "Python", "fork": False}, {"fork": True}
    ]):
        assert "Python (1)" in github_report("octocat", {})[0]
    assert "Upload" in resume_report(None, [], {})[0]
