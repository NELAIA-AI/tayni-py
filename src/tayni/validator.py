"""
TAYNI source code validator.
"""

from dataclasses import dataclass
from typing import List, Optional
import subprocess
import json
import tempfile
import os


@dataclass
class ValidationResult:
    """Result of validating TAYNI source code."""
    valid: bool
    node_count: int = 0
    errors: List[str] = None
    warnings: List[str] = None
    
    def __post_init__(self):
        if self.errors is None:
            self.errors = []
        if self.warnings is None:
            self.warnings = []


def validate(source: str, compiler_path: Optional[str] = None) -> ValidationResult:
    """
    Validate TAYNI source code.
    
    Args:
        source: TAYNI source code string
        compiler_path: Path to tayni-c compiler (auto-detected if not provided)
    
    Returns:
        ValidationResult with validation status and details
    """
    compiler = compiler_path or _find_compiler()
    
    if not compiler:
        return ValidationResult(
            valid=False,
            errors=["TAYNI compiler not found. Install from https://github.com/NELAIA-AI/tayni"]
        )
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.tyn', delete=False) as f:
        f.write(source)
        temp_path = f.name
    
    try:
        result = subprocess.run(
            [compiler, temp_path, "--check", "--json"],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            try:
                data = json.loads(result.stdout)
                return ValidationResult(
                    valid=True,
                    node_count=data.get("nodes", 0)
                )
            except json.JSONDecodeError:
                return ValidationResult(valid=True)
        else:
            errors = []
            for line in result.stderr.splitlines():
                if line.startswith("E:"):
                    errors.append(line)
            return ValidationResult(valid=False, errors=errors)
            
    except subprocess.TimeoutExpired:
        return ValidationResult(valid=False, errors=["Validation timed out"])
    except Exception as e:
        return ValidationResult(valid=False, errors=[str(e)])
    finally:
        os.unlink(temp_path)


def _find_compiler() -> Optional[str]:
    """Find the TAYNI compiler in common locations."""
    import shutil
    
    # Check PATH first
    compiler = shutil.which("tayni-c")
    if compiler:
        return compiler
    
    # Check common locations
    locations = [
        os.path.expanduser("~/.local/bin/tayni-c"),
        "/usr/local/bin/tayni-c",
        "/usr/bin/tayni-c",
        os.path.expanduser("~/bin/tayni-c"),
    ]
    
    # Windows locations
    if os.name == 'nt':
        locations.extend([
            os.path.expandvars(r"%LOCALAPPDATA%\tayni\tayni-c.exe"),
            os.path.expandvars(r"%PROGRAMFILES%\tayni\tayni-c.exe"),
            r"C:\tayni\tayni-c.exe",
        ])
    
    for loc in locations:
        if os.path.isfile(loc):
            return loc
    
    return None
