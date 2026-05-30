import pytest
from tts_app import validate_text


def test_validate_text_accepts_normal_text():
    result = validate_text("Hello world!")
    assert result == "Hello world!"


def test_validate_text_rejects_empty_text():
    with pytest.raises(ValueError, match="cannot be empty"):
        validate_text("   \n  ")


def test_validate_text_rejects_non_string():
    with pytest.raises(ValueError, match="must be a string"):
        validate_text(None)


def test_validate_text_removes_invalid_characters():
    result = validate_text("Hello\x00World\x07!")
    assert result == "HelloWorld!"


def test_validate_text_rejects_too_long_text():
    too_long = "x" * 5000
    with pytest.raises(ValueError, match="at most"):
        validate_text(too_long)
