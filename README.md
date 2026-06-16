# tayni-py

Python bindings for **TAYNI** (Typed AI Native Instructions) - a graph-based language for AI code generation that produces tiny native executables.

## Installation

```bash
pip install tayni
```

## Quick Start

```python
from tayni import Compiler, validate

# Validate TAYNI code
source = '''
.msg: "Hello from TAYNI!\\n"
.len: 18
.out: PRT .msg .len
'''

result = validate(source)
if result.valid:
    print(f"Valid TAYNI code with {result.node_count} nodes")

# Compile to native executable
compiler = Compiler()
binary = compiler.compile(source, target="linux")
with open("hello", "wb") as f:
    f.write(binary)
```

## Features

- **Validate** TAYNI source code
- **Compile** to native executables (Windows PE, Linux ELF, macOS Mach-O)
- **Cross-compile** from any platform to any target
- **Zero dependencies** - produced binaries have no runtime requirements

## API Reference

### `validate(source: str) -> ValidationResult`

Validate TAYNI source code without compiling.

```python
from tayni import validate

result = validate('.x: 42')
print(result.valid)       # True
print(result.node_count)  # 1
print(result.errors)      # []
```

### `Compiler`

Main compiler interface.

```python
from tayni import Compiler

compiler = Compiler()

# Compile to bytes
binary = compiler.compile(source, target="windows")

# Compile to file
compiler.compile_to_file(source, "output.exe", target="windows")

# Check syntax only
result = compiler.check(source)
```

### Targets

| Target | Description |
|--------|-------------|
| `windows` | Windows x64 PE executable |
| `linux` | Linux x64 ELF executable |
| `macos` | macOS x64 Mach-O executable |
| `macos-arm64` | macOS ARM64 (Apple Silicon) |

## Integration with AI Frameworks

### LangChain

```python
from langchain.tools import Tool
from tayni import Compiler

compiler = Compiler()

tayni_tool = Tool(
    name="tayni_compile",
    description="Compile TAYNI code to native executable",
    func=lambda code: compiler.compile(code, target="linux")
)
```

### Direct LLM Usage

```python
from tayni import validate, Compiler

# AI generates TAYNI code
ai_generated_code = '''
.a: 10
.b: 20
.sum: ADD .a .b
'''

# Validate before compiling
if validate(ai_generated_code).valid:
    compiler = Compiler()
    binary = compiler.compile(ai_generated_code)
```

## Binary Sizes

TAYNI produces extremely small executables:

| Platform | Hello World Size |
|----------|------------------|
| Linux ELF | 145 bytes |
| Windows PE | 1 KB |
| macOS x64 | 4 KB |
| macOS ARM64 | 16 KB |

## Links

- [TAYNI Compiler](https://github.com/NELAIA-AI/tayni)
- [TAYNI MCP Server](https://github.com/NELAIA-AI/tayni-mcp)
- [VS Code Extension](https://github.com/NELAIA-AI/vscode-tayni)

## License

MIT
