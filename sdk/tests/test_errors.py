import pytest

from zettos_ai.errors import (
    ZettosAIError,
    ModelInstanceNotFoundError,
    ModelBusyError,
    RequestParamInvalidError,
    code_to_exception,
)


def test_code_to_exception_maps_known_code():
    exc = code_to_exception(20006, "model instance not found")
    assert isinstance(exc, ModelInstanceNotFoundError)
    assert isinstance(exc, ZettosAIError)
    assert exc.code == 20006
    assert exc.message == "model instance not found"


def test_code_to_exception_busy():
    assert isinstance(code_to_exception(20003, "model busy"), ModelBusyError)


def test_code_to_exception_param_invalid():
    assert isinstance(code_to_exception(20002, ""), RequestParamInvalidError)


def test_code_to_exception_unknown_code_falls_back_to_base():
    exc = code_to_exception(29999, "weird")
    assert type(exc) is ZettosAIError
    assert exc.code == 29999


def test_error_is_raisable():
    with pytest.raises(ModelBusyError):
        raise code_to_exception(20003, "model busy")
