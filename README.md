# Local Linux Hardware Q&A Assistant

A Python-based AI assistant that answers natural-language questions about Linux system hardware using verified system information and a locally running Large Language Model (LLM).

Instead of manually executing terminal commands, users can ask questions such as:

- What processor does my laptop have?
- How many CPU cores are available?
- How much physical RAM is installed?
- How much RAM is available?
- Can I upgrade my RAM?
- How many memory slots are occupied?
- What speed are my RAM modules?
- What storage devices and GPU are detected?
- What motherboard and BIOS information is available?

The assistant combines deterministic hardware detection, controlled tool execution, contextual conversation routing, structured data validation, caching, and local AI response generation.

## Features

- **Natural Language Hardware Queries:** Ask questions about CPU, RAM, storage, GPU, motherboard, and BIOS.
- **Contextual Conversations:** Understand follow-up questions using recent conversation history.
- **Intelligent Tool Routing:** Combines keyword-based routing, contextual routing, and Ollama-powered tool selection.
- **Controlled Tool Execution:** Only predefined and registered hardware tools can be executed.
- **Structured Hardware Data:** Collects and normalizes hardware information into structured JSON.
- **Data Validation:** Uses Pydantic schemas to validate collected hardware information.
- **Hardware Data Caching:** Reuses recently collected information to reduce unnecessary system calls.
- **Local AI Processing:** Uses Ollama to run an LLM locally without requiring a cloud-based AI API.
- **Conversation Memory:** Maintains a bounded history of recent interactions.
- **Deterministic Responses:** Handles supported hardware questions directly using verified hardware data.
- **Graceful Error Handling:** Handles unavailable hardware information and unsupported questions without inventing results.
- **Rich CLI Interface:** Provides an interactive terminal experience.

## Architecture

The application follows a modular hardware-query pipeline.

### Architecture Diagram

```mermaid
flowchart TD
    A[User Question] --> B[Keyword Router]

    B -->|No direct match| C[Contextual Router]
    C -->|No context match| D[Ollama LLM Router]

    B --> E[Tool Allowlist Validation]
    C --> E
    D --> E

    E --> F[Hardware Tool Registry]
    F --> G[Hardware Data Collection]

    G --> H[Secure Command Execution]
    H --> I[Parsing and Normalization]

    I --> J[Pydantic Schema Validation]
    J --> K[Hardware Data Cache]

    K --> L[Deterministic Response Handler]
    L --> M[Local LLM Response Generation]

    M --> N[Hardware-Grounded Answer]
    N --> O[Conversation Memory]
```

### Request Processing Workflow

1. **User Input:** The user asks a natural-language question about hardware.
2. **Keyword Routing:** The keyword router identifies clearly defined hardware requests.
3. **Contextual Routing:** If the request is a follow-up, the contextual router checks recent conversation history.
4. **LLM Routing:** If deterministic routing cannot identify the required tools, Ollama selects from the available hardware tools.
5. **Tool Validation:** Selected tools are checked against the registered tool allowlist.
6. **Hardware Collection:** Approved tools collect information from Linux utilities and supported system interfaces.
7. **Command Execution:** Fixed executable paths and arguments are used with subprocess timeouts and `shell=False`.
8. **Data Processing:** Hardware information is parsed, normalized, and validated.
9. **Caching:** Recently collected information is reused when available.
10. **Response Generation:** Deterministic handlers or the local LLM generate an answer grounded in collected hardware data.
11. **Conversation Memory:** Completed interactions are stored for subsequent contextual questions.

### Main Component Responsibilities

| Component | Responsibility |
|---|---|
| `agent/assistant.py` | Coordinates the assistant workflow |
| `agent/router.py` | Keyword-based hardware query routing |
| `agent/context.py` | Contextual follow-up question routing |
| `agent/llm.py` | Local Ollama integration and LLM-based tool selection |
| `agent/prompt.py` | Defines instructions for the local LLM |
| `agent/response.py` | Generates deterministic hardware-grounded responses |
| `agent/memory.py` | Manages hardware caching and conversation memory |
| `tools/registry.py` | Registers and exposes approved hardware tools |
| `tools/cpu.py` | CPU information collection |
| `tools/memory.py` | RAM and memory information collection |
| `tools/storage.py` | Storage device detection |
| `tools/gpu.py` | GPU detection |
| `tools/motherboard.py` | Motherboard, BIOS, and memory topology detection |
| `core/executor.py` | Executes controlled Linux system commands |
| `core/parser.py` | Parses hardware command output |
| `core/schemas.py` | Validates hardware information structures |

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Core application development |
| Ollama | Local LLM runtime |
| Qwen 2.5 3B | Local language model |
| Pydantic | Data validation and schemas |
| psutil | System information collection |
| Rich | Interactive CLI interface |
| Requests | Ollama API communication |
| Pytest | Automated testing |
| Linux utilities | Hardware information collection |
| PowerShell WMI | Windows host hardware information through WSL2 |

## Project Structure

```text
linux-hardware-assistant/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── agent/
│   ├── assistant.py
│   ├── context.py
│   ├── llm.py
│   ├── prompt.py
│   ├── response.py
│   ├── memory.py
│   └── router.py
│
├── tools/
│   ├── registry.py
│   ├── cpu.py
│   ├── memory.py
│   ├── storage.py
│   ├── gpu.py
│   └── motherboard.py
│
├── core/
│   ├── executor.py
│   ├── parser.py
│   └── schemas.py
│
├── utils/
│   └── system_check.py
│
└── tests/
    ├── __init__.py
    ├── test_contextual_routing.py
    ├── test_deterministic_responses.py
    ├── test_memory.py
    ├── test_motherboard.py
    ├── test_motherboard_cache.py
    ├── test_powershell_security.py
    ├── test_reliability.py
    ├── test_router.py
    └── test_security.py
```

## Requirements

- Python 3.11 or higher
- Linux environment (Ubuntu recommended)
- Ollama installed and running
- Qwen 2.5 3B model downloaded
- Required Linux hardware utilities where supported

Hardware utilities include:

- `lscpu`
- `lsblk`
- `free`
- `dmidecode`
- `lspci`
- `nvidia-smi` (optional)

Some utilities or hardware details may be unavailable depending on the Linux distribution, permissions, virtualization environment, or installed drivers.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Rajesh-cpy/linux-hardware-assistant.git

cd linux-hardware-assistant
```

### 2. Create a virtual environment

```bash
python3 -m venv venv

source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

Install pytest if it is not already included:

```bash
pip install pytest
```

### 4. Install Ollama

Download and install Ollama from:

https://ollama.com/download

### 5. Download the local model

```bash
ollama pull qwen2.5:3b
```

### 6. Verify Ollama

```bash
curl http://127.0.0.1:11434/api/tags
```

Ensure the Ollama service is running before starting the assistant.

### 7. Run the application

```bash
python app.py
```

## Example Interaction

```text
You: How much RAM does my laptop have?

Assistant: Your system has 16 GB of physical RAM.
Linux running inside WSL2 can access approximately
7.43 GB in the current environment.
```

```text
You: Can I upgrade it?

Assistant: Your motherboard supports up to 32 GB
of RAM, and the currently detected configuration
has 16 GB installed.
```

```text
You: How many slots are occupied?

Assistant: Both memory slots are occupied.
Each slot contains an 8 GB memory module.
```

```text
You: What speed are they?

Assistant: The detected memory modules operate
at 3200 MHz.
```

The assistant uses recent conversation context to understand follow-up questions without requiring users to repeat the hardware category.

*Example values represent the development machine's observed hardware configuration.*

## Testing

The project includes automated tests covering:

- Hardware tool routing
- Contextual follow-up routing
- Deterministic hardware responses
- Conversation memory
- Hardware caching
- Motherboard and BIOS information
- PowerShell query allowlisting
- Command execution security
- Error handling and reliability

Run the complete test suite:

```bash
pytest -v
```

Run focused security tests:

```bash
pytest tests/test_security.py tests/test_powershell_security.py -v
```

Run Python compilation checks:

```bash
python -m compileall -q agent tools core tests
```

### Test Coverage

The expanded test suite includes deterministic response checks, contextual routing, cache behavior, PowerShell allowlist validation, and subprocess security tests.

The latest expected full-suite result is **94 passed, with 14 subtests passed**. Run `pytest -v` to verify the result in your local environment.

## Security Approach

Security is an important part of this application because it interacts with system-level hardware utilities.

The application follows these principles:

- Uses a predefined registry of approved hardware tools.
- Validates LLM-selected tools against the registered allowlist.
- Rejects unknown tool names and unauthorized tool requests.
- Avoids arbitrary shell command execution.
- Uses controlled executable paths and predefined argument lists.
- Executes subprocesses with `shell=False`.
- Applies execution timeouts.
- Restricts PowerShell execution to predefined WMI queries.
- Handles command failures without exposing unnecessary internal system details.
- Avoids unnecessary root privileges.
- Uses structured schemas to validate collected hardware data.
- Prevents the LLM from treating unavailable or unverified information as confirmed hardware facts.

The LLM interprets questions and generates explanations. Actual hardware information is collected through registered system tools.

## WSL2 Environment Notes

This project was developed and tested using Ubuntu 24.04 inside WSL2 on Windows.

WSL2 exposes a virtualized Linux environment, so some hardware information may differ from the physical Windows host.

For example:

- Linux-visible RAM can be lower than the physical RAM installed in the laptop.
- GPU detection may report a virtual or Microsoft Basic Render Driver instead of the physical GPU model.
- Some motherboard and BIOS information may require Windows-side access.
- Certain Linux hardware utilities may not expose complete physical hardware details inside WSL2.

Where supported, the application uses Windows WMI through predefined PowerShell queries to retrieve host motherboard, BIOS, and memory module information.

The application distinguishes between Linux environment-visible resources and physical host hardware information rather than assuming they are identical.

## Future Improvements

- Add support for more hardware categories.
- Improve hardware detection across different Linux distributions.
- Expand GPU detection for NVIDIA, AMD, and integrated graphics.
- Improve error recovery and fallback strategies.
- Add a graphical user interface.
- Expand automated tests across additional hardware configurations.
- Improve LLM routing reliability and response evaluation.

## Author

**Rajesh**

- GitHub: https://github.com/Rajesh-cpy
- Portfolio: https://portfolio-q81q.vercel.app/

---

Built with Python, Linux system utilities, and locally running AI models.
