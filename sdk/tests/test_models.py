from zettos_ai.models import ModelInfo, TaskStatus


def test_model_info_from_dict():
    info = ModelInfo.from_dict(
        {"instance_id": "llm_1", "model_type": "llm", "status": 1}
    )
    assert info.instance_id == "llm_1"
    assert info.model_type == "llm"
    assert info.status == 1


def test_task_status_defaults_when_optional_missing():
    st = TaskStatus.from_dict({"task_id": "t1", "status": "running"})
    assert st.task_id == "t1"
    assert st.status == "running"
    assert st.progress == -1.0
    assert st.error == ""


def test_task_status_full():
    st = TaskStatus.from_dict(
        {"task_id": "t2", "status": "failed", "progress": 0.5, "error": "boom"}
    )
    assert st.progress == 0.5
    assert st.error == "boom"
    assert st.is_terminal()
