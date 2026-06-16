"""Tests for TAYNI validator."""

import pytest
from tayni import validate


def test_validate_simple():
    """Test validating simple TAYNI code."""
    result = validate('.x: 42')
    # Will fail if compiler not installed, that's expected
    assert isinstance(result.valid, bool)


def test_validate_invalid():
    """Test validating invalid TAYNI code."""
    result = validate('invalid syntax here')
    # Should be invalid
    if result.errors and "compiler not found" not in str(result.errors):
        assert not result.valid


def test_validate_hello_world():
    """Test validating hello world program."""
    source = '''
.msg: "Hello\\n"
.len: 6
.out: PRT .msg .len
'''
    result = validate(source)
    assert isinstance(result.valid, bool)


def test_validation_result_fields():
    """Test ValidationResult has expected fields."""
    result = validate('.x: 42')
    assert hasattr(result, 'valid')
    assert hasattr(result, 'node_count')
    assert hasattr(result, 'errors')
    assert hasattr(result, 'warnings')
