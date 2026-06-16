"""
TAYNI - Typed AI Native Instructions

Python bindings for the TAYNI compiler.
"""

from .compiler import Compiler, CompileResult
from .validator import validate, ValidationResult

__version__ = "0.1.0"
__all__ = ["Compiler", "CompileResult", "validate", "ValidationResult"]
