"""
TAYNI compiler interface.
"""

from dataclasses import dataclass
from typing import Optional, Literal
import subprocess
import tempfile
import os

from .validator import _find_compiler


Target = Literal["windows", "linux", "macos", "macos-arm64"]


@dataclass
class CompileResult:
    """Result of compiling TAYNI source code."""
    success: bool
    binary: Optional[bytes] = None
    output_path: Optional[str] = None
    errors: list = None
    binary_size: int = 0
    
    def __post_init__(self):
        if self.errors is None:
            self.errors = []


class Compiler:
    """
    TAYNI compiler interface.
    
    Example:
        compiler = Compiler()
        binary = compiler.compile(source, target="linux")
    """
    
    def __init__(self, compiler_path: Optional[str] = None):
        """
        Initialize the compiler.
        
        Args:
            compiler_path: Path to tayni-c compiler (auto-detected if not provided)
        """
        self.compiler_path = compiler_path or _find_compiler()
        if not self.compiler_path:
            raise RuntimeError(
                "TAYNI compiler not found. "
                "Install from https://github.com/NELAIA-AI/tayni/releases"
            )
    
    def compile(
        self,
        source: str,
        target: Target = None,
        quiet: bool = True
    ) -> bytes:
        """
        Compile TAYNI source code to native binary.
        
        Args:
            source: TAYNI source code string
            target: Target platform (windows, linux, macos, macos-arm64)
            quiet: Suppress compiler output
        
        Returns:
            Binary data of the compiled executable
        
        Raises:
            CompileError: If compilation fails
        """
        result = self._compile_internal(source, target, quiet)
        if not result.success:
            raise CompileError(result.errors)
        return result.binary
    
    def compile_to_file(
        self,
        source: str,
        output_path: str,
        target: Target = None,
        quiet: bool = True
    ) -> CompileResult:
        """
        Compile TAYNI source code to a file.
        
        Args:
            source: TAYNI source code string
            output_path: Path for output executable
            target: Target platform
            quiet: Suppress compiler output
        
        Returns:
            CompileResult with compilation details
        """
        result = self._compile_internal(source, target, quiet, output_path)
        return result
    
    def check(self, source: str) -> CompileResult:
        """
        Check TAYNI source code syntax without compiling.
        
        Args:
            source: TAYNI source code string
        
        Returns:
            CompileResult with validation status
        """
        with tempfile.NamedTemporaryFile(mode='w', suffix='.tyn', delete=False) as f:
            f.write(source)
            temp_path = f.name
        
        try:
            result = subprocess.run(
                [self.compiler_path, temp_path, "--check", "--json"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            return CompileResult(
                success=result.returncode == 0,
                errors=result.stderr.splitlines() if result.returncode != 0 else []
            )
        finally:
            os.unlink(temp_path)
    
    def _compile_internal(
        self,
        source: str,
        target: Optional[Target],
        quiet: bool,
        output_path: Optional[str] = None
    ) -> CompileResult:
        """Internal compilation implementation."""
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.tyn', delete=False) as f:
            f.write(source)
            temp_source = f.name
        
        if output_path is None:
            temp_output = tempfile.mktemp()
        else:
            temp_output = output_path
        
        try:
            args = [self.compiler_path, temp_source, "-o", temp_output]
            
            if target:
                target_flags = {
                    "windows": "--emit-pe",
                    "linux": "--emit-elf",
                    "macos": "--emit-macho",
                    "macos-arm64": "--emit-macho-arm64"
                }
                if target in target_flags:
                    args.append(target_flags[target])
            
            if quiet:
                args.append("--quiet")
            
            result = subprocess.run(
                args,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode != 0:
                return CompileResult(
                    success=False,
                    errors=result.stderr.splitlines()
                )
            
            # Determine actual output path (may have .exe added)
            actual_output = temp_output
            if target == "windows" and not temp_output.endswith(".exe"):
                actual_output = temp_output + ".exe"
            
            if os.path.exists(actual_output):
                with open(actual_output, 'rb') as f:
                    binary = f.read()
                
                return CompileResult(
                    success=True,
                    binary=binary,
                    output_path=actual_output if output_path else None,
                    binary_size=len(binary)
                )
            else:
                return CompileResult(
                    success=False,
                    errors=["Output file not created"]
                )
                
        except subprocess.TimeoutExpired:
            return CompileResult(success=False, errors=["Compilation timed out"])
        except Exception as e:
            return CompileResult(success=False, errors=[str(e)])
        finally:
            os.unlink(temp_source)
            if output_path is None and os.path.exists(temp_output):
                os.unlink(temp_output)
            # Clean up .exe variant if created
            exe_path = temp_output + ".exe"
            if output_path is None and os.path.exists(exe_path):
                os.unlink(exe_path)


class CompileError(Exception):
    """Raised when TAYNI compilation fails."""
    
    def __init__(self, errors: list):
        self.errors = errors
        super().__init__("\n".join(errors))
