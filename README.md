# Local Linux Hardware Q&A Assistant

![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![Ollama](https://img.shields.io/badge/LLM-Ollama-black)
![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20WSL2-orange)
![Tests](https://img.shields.io/badge/Tests-106%20Passed-success)

A Python-based AI assistant that answers natural-language questions about computer hardware using verified system information and a locally running Large Language Model (LLM).

Instead of manually running terminal commands, users can ask questions such as:

- What processor does my laptop have?
- How many CPU cores and threads are available?
- How much physical RAM is installed?
- How much RAM can Linux currently access?
- Can I upgrade my RAM?
- How many memory slots are occupied?
- What speed are my RAM modules?
- What storage devices are detected?
- What graphics driver is available?
- What motherboard and BIOS information can be retrieved?

The project combines controlled hardware-tool execution, structured data validation, contextual routing, caching, deterministic responses, and local AI processing.

## Features

- **Natural-language hardware queries:** Ask about CPU, RAM, storage, GPU, motherboard, and BIOS.
- **Contextual conversations:** Understand follow-up questions using recent conversation history.
- **Intelligent tool routing:** Combines keyword-based routing, contextual routing, and LLM-assisted tool selection.
- **Controlled tool execution:** Only predefined and registered hardware tools can be executed.
- **Structured hardware data:** Collects and normalizes system information into JSON.
- **Data validation:** Uses Pydantic schemas to validate collected hardware information.
- **Hardware caching:** Reuses recently collected information to reduce unnecessary system calls.
- **Local AI processing:** Uses Ollama to run an LLM locally without requiring a cloud-based AI API.
- **Conversation memory:** Maintains a bounded history of recent interactions.
- **Deterministic responses:** Answers supported hardware questions directly from verified data.
- **RAM upgrade analysis:** Combines installed memory, motherboard capacity, and memory-slot information.
- **WSL2 awareness:** Distinguishes Linux-visible resources from available Windows host hardware information.
- **Graceful error handling:** Reports unavailable information instead of inventing hardware details.
- **Rich CLI:** Provides an interactive terminal interface.

## Architecture

The application follows a modular pipeline that separates question understanding, tool selection, hardware collection, validation, and response generation.

### Architecture diagram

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
    I --> J[Pydantic Validation]
    J --> K[Hardware Data Cache]

    K --> L{Deterministic Answer Available?}
    L -->|Yes| M[Deterministic Response]
    L -->|No| N[Local LLM Response Generation]

    M --> O[Hardware-Grounded Answer]
    N --> O
    O --> P[Conversation Memory]
```

### Request processing workflow

1. **User input:** The user asks a natural-language hardware question.
2. **Keyword routing:** Identifies clearly defined hardware requests.
3. **Contextual routing:** Uses recent conversation history to interpret follow-up questions.
4. **LLM routing:** Ollama selects from available hardware tools when deterministic routing cannot identify the required tools.
5. **Tool validation:** Selected tools are checked against the registered tool allowlist.
6. **Hardware collection:** Approved tools retrieve information from Linux utilities and supported system interfaces.
7. **Secure execution:** Commands use controlled executable paths, predefined arguments, timeouts, and `shell=False`.
8. **Data processing:** Hardware output is parsed, normalized, and validated.
9. **Caching:** Recently collected hardware information is reused when available.
10. **Response generation:** Deterministic handlers answer supported questions; otherwise, the local LLM generates a response grounded in collected data.
11. **Conversation memory:** Completed interactions are retained for contextual follow-up questions.

### Main component responsibilities

| Component | Responsibility |
|---|---|
| `agent/assistant.py` | Coordinates the assistant workflow and tool selection |
| `agent/router.py` | Keyword-based hardware query routing |
| `agent/context.py` | Contextual follow-up question routing |
| `agent/llm.py` | Ollama integration and LLM-assisted tool selection |
| `agent/prompt.py` | Instructions for the local LLM |
| `agent/response.py` | Deterministic hardware-grounded responses |
| `agent/memory.py` | Hardware caching and conversation memory |
| `tools/registry.py` | Registers and exposes approved hardware tools |
| `tools/cpu.py` | CPU information collection |
| `tools/memory.py` | RAM and memory information collection |
| `tools/storage.py` | Storage device detection |
| `tools/gpu.py` | GPU detection |
| `tools/motherboard.py` | Motherboard, BIOS, and memory topology detection |
| `core/executor.py` | Controlled system command execution |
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

Hardware information availability depends on the operating system, permissions, virtualization environment, installed utilities, and hardware drivers.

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

Install pytest if it is not already available:

```bash
pip install pytest
```

### 4. Install Ollama

Download and install Ollama:

https://ollama.com/download

### 5. Download the local model

```bash
ollama pull qwen2.5:3b
```

### 6. Verify Ollama

```bash
curl http://127.0.0.1:11434/api/tags
```

Make sure the Ollama service is running before starting the assistant.

### 7. Run the application

```bash
python app.py
```

Use `/help` to view the available CLI commands and `/exit` to close the application.

## Example Interaction

### CPU information

```text
You: What processor does my laptop have?

Assistant: Your detected processor is AMD Ryzen 5 5600H
with Radeon Graphics.
```

### RAM information

```text
You: How much RAM does my laptop have?

Assistant: Your laptop has 16.00 GB of installed physical RAM.
WSL2 currently sees approximately 7.43 GB of RAM.
```

### RAM upgrade analysis

```text
You: Can I upgrade my RAM?

Assistant: Your laptop currently has 16.0 GB of physical RAM
installed. The motherboard reports a maximum supported
capacity of 32.0 GB.

Currently, 2 of 2 RAM slots are occupied. Increasing capacity
may require replacing existing modules rather than adding
another one.
```

### Storage information

```text
You: What storage devices do I have?

Assistant: Your system exposes 3 storage devices:

- sda: 0.38 GB, Virtual/Unknown, ext4
- sdb: 2.00 GB, Virtual/Unknown, swap
- sdc: 1024.00 GB, Virtual/Unknown, ext4

WSL2 note: These are the block devices visible inside the
Linux environment, not confirmed separate physical drives.
```

### Graphics information

```text
You: What graphics driver do I have?

Assistant: Your system has a graphics device identified as
Microsoft Corporation Basic Render Driver.

The environment does not confirm this as a physical GPU.
```

Example values represent the development machine's observed hardware configuration. Results will vary across systems.

The assistant also supports contextual follow-ups, so users can ask questions such as "Can I upgrade it?" without repeating the hardware category.



## Application Screenshots

### CPU and RAM Information
![CPU and RAM Demo](assets/cpu-ram-demo.png)

### RAM Upgrade Analysis
![RAM Upgrade Demo](assets/ram-upgrade-demo.png)

### Storage and Graphics Information
![Storage and GPU Demo](assets/storage-gpu-demo.png)




## Testing

The project includes automated tests covering:

- Hardware tool routing
- Contextual follow-up routing
- Deterministic hardware responses
- CPU, RAM, storage, motherboard, and BIOS responses
- RAM upgrade tool selection
- Hardware caching and cache expiration
- Conversation memory
- PowerShell query allowlisting
- Command execution security
- Error handling and reliability
- WSL2 hardware reporting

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

### Latest test results

**106 tests passed, with 14 subtests passed.**

The full test suite completed successfully in approximately 2.18 seconds in the development environment.

## Security Approach

Security is important because the application interacts with system-level hardware utilities.

The application follows these principles:

- Uses a predefined registry of approved hardware tools.
- Validates LLM-selected tools against the registered allowlist.
- Rejects unknown tools and unauthorized tool requests.
- Avoids arbitrary shell command execution.
- Uses controlled executable paths and predefined argument lists.
- Executes subprocesses with `shell=False`.
- Applies execution timeouts.
- Restricts PowerShell execution to predefined WMI queries.
- Handles command failures without exposing unnecessary internal system details.
- Avoids unnecessary root privileges.
- Uses structured schemas to validate collected hardware data.
- Prevents unavailable or unverified information from being presented as confirmed hardware facts.

The LLM is responsible for interpreting questions and generating explanations. Actual hardware information is collected through registered system tools.

## WSL2 Environment Notes

This project was developed and tested using Ubuntu 24.04 inside WSL2 on Windows.

WSL2 provides a virtualized Linux environment. Therefore, Linux-visible hardware information may differ from the physical Windows host.

Important considerations:

- Linux-visible RAM can be lower than the physical RAM installed in the laptop.
- Storage devices exposed inside WSL2 may be virtual block devices rather than individually identifiable physical drives.
- GPU detection may report a virtual or Microsoft Basic Render Driver instead of the physical GPU model.
- Some motherboard and BIOS information may require Windows-side access.
- Certain Linux hardware utilities may not expose complete physical hardware details inside WSL2.

Where supported, the application uses predefined PowerShell WMI queries to retrieve Windows host motherboard, BIOS, and memory module information.

The assistant distinguishes between Linux environment-visible resources and physical host hardware information instead of assuming they are identical.

## Future Improvements

- Expand hardware detection across more Linux distributions.
- Improve GPU detection for NVIDIA, AMD, and integrated graphics.
- Add additional hardware categories and diagnostic tools.
- Improve error recovery and fallback strategies.
- Add a graphical user interface.
- Expand automated tests across different hardware configurations.
- Improve LLM routing reliability and response evaluation.

## Author

**Rajesh**

- GitHub: https://github.com/Rajesh-cpy
- Portfolio: https://portfolio-q81q.vercel.app/

---

Built with Python, Linux system utilities, and locally running AI models.
