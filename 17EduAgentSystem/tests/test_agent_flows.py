"""End-to-end API tests using the explicit Fake LLM provider."""

import os

os.environ.setdefault("LLM_PROVIDER", "fake")
os.environ.setdefault("APP_ENV", "test")

from fastapi.testclient import TestClient

from backend.app.core.config import Settings
from backend.app.main import create_app


def client():
    settings = Settings(
        app_env="test",
        llm_provider="fake",
        cors_origins=["http://localhost:5173"],
        log_file="logs/agent-flow-test.log",
    )
    return TestClient(create_app(settings), raise_server_exceptions=False)


def test_outline_fake_flow_is_structured_and_labelled():
    with client() as api:
        response = api.post("/api/v1/outlines", json={
            "course_name": "初中物理",
            "course_description": "力学基础",
            "difficulty_level": "初级",
            "target_audience": "初二学生",
        })
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["chapters"][0]["sections"][0]["knowledge_points"]
    assert data["is_simulated"] is True


def test_outline_graph_parameters_archive_versions_reuse_and_exports():
    with client() as api:
        generated = api.post("/api/v1/outlines", json={
            "course_name": "职业教育Python",
            "course_description": "面向实训的Python课程",
            "difficulty_level": "中级",
            "target_audience": "高职学生",
            "total_hours": 24,
            "chapter_count": 3,
            "knowledge_density": "compact",
            "teaching_scenario": "vocational",
        })
        assert generated.status_code == 200
        data = generated.json()["data"]
        assert len(data["chapters"]) == 3
        assert data["execution_trace"] == [
            "coordinator", "chapter_agent", "section_agent", "knowledge_agent", "quality_agent"
        ]
        assert data["quality_report"]["passed"] is True
        assert data["outline_id"]
        assert data["version"] == 1

        history = api.get("/api/v1/outlines")
        assert any(item["outline_id"] == data["outline_id"] for item in history.json()["data"])

        versioned = api.post(
            f"/api/v1/outlines/{data['outline_id']}/versions",
            json={"content": data, "change_note": "教师审核版"},
        )
        assert versioned.status_code == 200
        assert versioned.json()["data"]["version"] == 2

        versions = api.get(f"/api/v1/outlines/{data['outline_id']}/versions")
        assert len(versions.json()["data"]) == 2

        reused = api.post(
            f"/api/v1/outlines/{data['outline_id']}/reuse", json={"version": 1}
        )
        assert reused.status_code == 200
        assert reused.json()["data"]["outline_id"] != data["outline_id"]

        for export_format, content_type in (
            ("json", "application/json"),
            ("xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"),
            ("docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
        ):
            exported = api.get(
                f"/api/v1/outlines/{data['outline_id']}/export",
                params={"format": export_format},
            )
            assert exported.status_code == 200
            assert content_type in exported.headers["content-type"]
            assert exported.content


def test_planner_creates_exact_days_and_executes_one_day_at_a_time():
    with client() as api:
        created = api.post("/api/v1/learning-plans", json={
            "total_days": 2, "subject": "数学", "weak_points": ["函数"]
        })
        assert created.status_code == 200
        thread_id = created.json()["data"]["thread_id"]

        detail = api.get(f"/api/v1/learning-plans/{thread_id}").json()["data"]
        assert len(detail["days"]) == 2
        assert detail["current_day_index"] == 0

        first = api.post("/api/v1/learning-plans/executions", json={
            "thread_id": thread_id, "accuracy": 0.75, "actual_time_ratio": 1.2
        })
        assert first.status_code == 200
        assert first.json()["data"]["current_day"] == 1

        second = api.post("/api/v1/learning-plans/executions", json={
            "thread_id": thread_id, "accuracy": 0.8, "actual_time_ratio": 1.0
        })
        assert second.json()["data"]["status"] == "completed"

        status = api.get(f"/api/v1/learning-plans/{thread_id}/status").json()["data"]
        assert status["total_days"] == 2
        assert status["days_completed"] == 2
        assert status["status"] == "completed"


def test_qa_full_lifecycle_and_knowledge_upload():
    with client() as api:
        created = api.post("/api/v1/qa/conversations").json()["data"]
        conversation_id = created["conversation_id"]
        uploaded = api.post("/api/v1/qa/conversations/upload", json={
            "conversation_id": conversation_id,
            "entries": [{"content": "牛顿第二定律是 F=ma", "metadata": None}],
        })
        assert uploaded.status_code == 200

        answer = api.post("/api/v1/qa/conversations/message", json={
            "conversation_id": conversation_id, "question": "什么是牛顿第二定律？"
        })
        assert answer.status_code == 200
        assert answer.json()["data"]["answer"]
        assert answer.json()["data"]["is_simulated"] is True

        deleted = api.request("DELETE", "/api/v1/qa/conversations/delete", json={
            "conversation_id": conversation_id
        })
        assert deleted.status_code == 200


def test_explainer_full_lifecycle_and_invalid_difficulty():
    with client() as api:
        created = api.post("/api/v1/explanations", json={"difficulty": "beginner"})
        session_id = created.json()["data"]["session_id"]
        explained = api.post("/api/v1/explanations/explain", json={
            "session_id": session_id,
            "question": "勾股定理是什么？",
            "difficulty": "beginner",
        })
        assert explained.status_code == 200
        assert explained.json()["data"]["explanation"]
        assert explained.json()["data"]["is_simulated"] is True

        invalid = api.post("/api/v1/explanations/difficulty", json={
            "session_id": session_id, "difficulty": "impossible"
        })
        assert invalid.status_code == 422


def test_exam_generation_stats_and_invalid_input():
    with client() as api:
        generated = api.post("/api/v1/exams", json={
            "subject": "数学",
            "knowledge_points": ["函数"],
            "question_count": 3,
            "duration": 30,
        })
        assert generated.status_code == 200
        data = generated.json()["data"]
        assert len(data["exam"]["questions"]) == 3
        assert data["is_simulated"] is True

        stats = api.post("/api/v1/exams/stats", json=data)
        assert stats.status_code == 200
        assert stats.json()["data"]["total_questions"] == 3

        invalid = api.post("/api/v1/exams", json={
            "subject": "数学", "knowledge_points": [], "question_count": 0, "duration": 0
        })
        assert invalid.status_code == 422


def test_errors_keep_request_id():
    with client() as api:
        response = api.post(
            "/api/v1/exams",
            json={},
            headers={"X-Request-ID": "req_contract_test"},
        )
    assert response.status_code == 422
    assert response.json()["request_id"] == "req_contract_test"


def test_tutoring_flow_and_validation():
    with client() as api:
        response = api.post("/api/v1/tutoring", json={
            "question": "一元二次方程怎么求解？",
            "subject": "数学",
            "level": "初中",
        })
        invalid = api.post("/api/v1/tutoring", json={"question": ""})
    assert response.status_code == 200
    assert response.json()["data"]["answer"]
    assert response.json()["data"]["is_simulated"] is True
    assert invalid.status_code == 422


def test_presentation_outline_flow_and_validation():
    with client() as api:
        response = api.post("/api/v1/presentations", json={
            "topic": "勾股定理",
            "audience": "初二学生",
            "slide_count": 8,
        })
        legacy = api.post("/api/ppt-assistant", json={"topic": "光合作用"})
        invalid = api.post("/api/v1/presentations", json={
            "topic": "测试", "slide_count": 2
        })
    assert response.status_code == 200
    assert len(response.json()["data"]["slides"]) == 8
    assert response.json()["data"]["is_simulated"] is True
    assert legacy.status_code == 200
    assert invalid.status_code == 422


def test_formative_grading_flow_and_teacher_review_flag():
    with client() as api:
        response = api.post("/api/v1/grading", json={
            "content": "这是一篇关于环境保护的作业。我们应该节约能源、减少浪费。",
            "max_score": 100,
        })
        legacy = api.post("/api/grading", json={"content": "有效作业内容"})
        invalid = api.post("/api/v1/grading", json={"content": ""})
    assert response.status_code == 200
    data = response.json()["data"]
    assert 0 <= data["score"] <= data["max_score"]
    assert data["requires_teacher_review"] is True
    assert data["is_simulated"] is True
    assert legacy.status_code == 200
    assert invalid.status_code == 422


def test_classroom_and_mistake_analysis_flows():
    with client() as api:
        classroom = api.post("/api/v1/classroom", json={
            "subject": "数学",
            "grade": "初二",
            "chapter": "一次函数",
            "knowledge_points": ["函数图像"],
            "duration_minutes": 45,
        })
        mistake = api.post("/api/v1/mistake-analysis", json={
            "subject": "数学",
            "chapter": "一次函数",
            "knowledge_point": "函数图像",
            "question_content": "画出 y=2x+1 的图像",
            "question_type": "解答题",
            "correct_answer": "取点并连成直线",
            "student_answer": "只画了一个点",
        })
    assert classroom.status_code == 200
    assert classroom.json()["data"]["activities"]
    assert mistake.status_code == 200
    assert mistake.json()["data"]["improvement_suggestions"]


def test_shared_knowledge_base_crud_and_new_conversation_inheritance():
    with client() as api:
        created = api.post("/api/v1/knowledge-base", json={
            "title": "物理公式",
            "content": "牛顿第二定律是 F=ma。",
        })
        assert created.status_code == 200
        entry_id = created.json()["data"]["id"]

        entries = api.get("/api/v1/knowledge-base")
        assert any(item["id"] == entry_id for item in entries.json()["data"])

        conversation = api.post("/api/v1/qa/conversations").json()["data"]
        detail = api.post("/api/v1/qa/conversations/detail", json={
            "conversation_id": conversation["conversation_id"]
        })
        assert detail.json()["data"]["knowledge_count"] >= 1

        deleted = api.delete(f"/api/v1/knowledge-base/{entry_id}")
        assert deleted.status_code == 200
