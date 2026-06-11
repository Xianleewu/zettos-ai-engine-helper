import pytest

from zettos_ai.capabilities._common import extract_vector, file_kwargs


def test_extract_vector_from_dict():
    assert extract_vector({"vector": [0.1, 0.2]}) == [0.1, 0.2]


def test_extract_vector_from_bare_list():
    assert extract_vector([0.3, 0.4]) == [0.3, 0.4]


def test_extract_vector_missing_returns_empty():
    assert extract_vector({}) == []


def test_file_kwargs_with_path():
    assert file_kwargs("/data/img.png", None) == {"source_path": "/data/img.png"}


def test_file_kwargs_with_base64():
    assert file_kwargs(None, "QUJD") == {"base64": "QUJD"}


def test_file_kwargs_requires_one():
    with pytest.raises(ValueError):
        file_kwargs(None, None)
