"""Tests for TAYNI compiler."""

import pytest
from tayni import Compiler, CompileResult


def test_compiler_init():
    """Test compiler initialization."""
    try:
        compiler = Compiler()
        assert compiler.compiler_path is not None
    except RuntimeError as e:
        # Expected if compiler not installed
        assert "not found" in str(e)


def test_compile_result_fields():
    """Test CompileResult has expected fields."""
    result = CompileResult(success=True)
    assert hasattr(result, 'success')
    assert hasattr(result, 'binary')
    assert hasattr(result, 'output_path')
    assert hasattr(result, 'errors')
    assert hasattr(result, 'binary_size')


def test_check_syntax():
    """Test syntax checking."""
    try:
        compiler = Compiler()
        result = compiler.check('.x: 42')
        assert isinstance(result.success, bool)
    except RuntimeError:
        pytest.skip("Compiler not installed")
