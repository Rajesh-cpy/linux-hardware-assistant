
# Local Linux Hardware Q&A Assistant

An AI-powered local Linux hardware assistant that answers natural-language questions about computer hardware using verified system information.

## Features

- Natural-language hardware questions.
- Local LLM integration using Ollama and Qwen 2.5 3B.
- CPU, RAM, storage, GPU and motherboard detection.
- Approved hardware tool registry.
- Secure subprocess execution using fixed commands.
- Input validation and execution timeouts.
- Hardware data validation using Pydantic.
- Temporary hardware caching.
- Multi-turn conversation memory.
- Context-aware follow-up questions.
- Deterministic storage responses.
- Interactive terminal interface using Rich.
- Automated security and reliability tests.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3 |
| AI Model | Qwen 2.5 3B |
| LLM Runtime | Ollama |
| Data Validation | Pydantic |
| System Monitoring | psutil |
| CLI Interface | Rich |
| Testing | unittest |
| Environment | Ubuntu 24.04 / WSL2 |

## Project Structure

```text
linux-hardware-assistant/
├── agent/
│   ├── assistant.py
│   ├── llm.py
│   ├── prompt.py
│   ├── response.py
│   ├── router.py
│   └── memory.py
├── core/
│   ├── executor.py
│   ├── parser.py
│   └── schemas.py
├── tools/
│   ├── registry.py
│   ├── cpu.py
│   ├── memory.py
│   ├── storage.py
│   ├── gpu.py
│   └── motherboard.py
├── tests/
│   ├── test_security.py
│   └── test_reliability.py
├── utils/
│   └── system_check.py
├── app.py
├── requirements.txt
└── README.md
```

## Installation

### 1. Install Linux dependencies

```bash
sudo apt update

sudo apt install -y \
python3 python3-pip python3-venv \
pciutils dmidecode util-linux procps
```

### 2. Clone or open the project

```bash
cd ~/linux-hardware-assistant
```

### 3. Create virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 5. Install Ollama

Install Ollama and download the model:

```bash
ollama pull qwen2.5:3b
```

Ensure the Ollama service is running.

## Run the Application

```bash
python app.py
```

## Example Questions

- What processor do I have?
- How many physical and logical cores does my CPU have?
- How much RAM is available?
- Show my storage devices.
- Which graphics processor is detected?
- Show my complete hardware specifications.

## CLI Commands

| Command | Description |
|---|---|
| /help | Display help |
| /clear | Clear conversation history |
| /cache | Display hardware cache |
| /refresh | Clear hardware cache |
| /exit | Exit application |

## Security Design

- Only predefined hardware tools are permitted.
- Arbitrary shell commands are not accepted.
- Commands use fixed executable paths and arguments.
- Subprocess execution uses shell=False.
- Execution timeouts are enforced.
- LLM tool selections are validated against an allowlist.
- Hardware results are validated before AI response generation.
- Hardware information is treated as untrusted input.

## Testing

Run the automated tests:

```bash
python -m unittest discover -s tests -v
```

Current test results:

- Security tests: 8 passed.
- Reliability tests: 8 passed.
- Total: 16 passed.

## Environment Limitations

This project was developed and tested using Ubuntu 24.04 under WSL2.

WSL2 virtualizes hardware access. Therefore:

- Reported RAM may represent memory available to WSL2.
- Storage devices may appear as virtual disks.
- Physical GPU identification may be unavailable.
- Motherboard and BIOS details may not be exposed.

The assistant reports unavailable information instead of assuming physical hardware specifications.

## Future Improvements

- Native Linux hardware detection.
- Improved GPU detection and driver information.
- More comprehensive hardware compatibility checks.
- GUI interface.
- Persistent conversation storage.
- Additional automated integration tests.



## System Architecture

The application follows a modular architecture with separate components for user interaction, AI reasoning, hardware detection, data validation and response generation.

### Architecture Diagram

```mermaid
flowchart TD
    A["User"] --> B["Rich CLI - app.py"]
    B --> C["Assistant Orchestrator"]

    C --> D["LLM Tool Selection - Ollama"]
    D --> E["Tool Selection Validation"]

    E --> F["Hardware Tool Registry"]
    F --> G["CPU Detection"]
    F --> H["RAM Detection"]
    F --> I["Storage Detection"]
    F --> J["GPU Detection"]
    F --> K["Motherboard Detection"]

    C <--> L["Hardware Cache"]
    C <--> M["Conversation Memory"]

    G --> N["Hardware Results"]
    H --> N
    I --> N
    J --> N
    K --> N

    N --> O["Pydantic Validation"]
    O --> P["AI Response Generation"]
    P --> Q["Final Answer"]
    Q --> B
```

### Component Responsibilities

| Component | Responsibility |
|---|---|
| `app.py` | Provides the interactive terminal interface. |
| `agent/assistant.py` | Coordinates the complete question-answering workflow. |
| `agent/llm.py` | Selects approved hardware tools using Ollama. |
| `agent/router.py` | Provides keyword-based routing fallback. |
| `agent/prompt.py` | Defines system instructions for the assistant. |
| `agent/response.py` | Generates answers from verified hardware data. |
| `agent/memory.py` | Manages conversation history and hardware caching. |
| `tools/registry.py` | Controls access to approved hardware functions. |
| `tools/` | Collects CPU, RAM, storage, GPU and motherboard information. |
| `core/executor.py` | Executes predefined system commands securely. |
| `core/schemas.py` | Validates hardware snapshots using Pydantic. |
| `utils/system_check.py` | Detects the Linux environment and available utilities. |
| `tests/` | Contains automated security and reliability tests. |

### Request Processing Workflow

1. The user submits a natural-language question.
2. The assistant passes the question and conversation context to the local LLM.
3. The selected tool names are checked against the approved tool registry.
4. Hardware information is retrieved from the cache or collected using the relevant hardware functions.
5. The collected data is validated using Pydantic.
6. The response generator creates an explanation using the verified hardware information.
7. The answer is displayed in the terminal.
8. The successful conversation turn is stored for follow-up questions.



## License

For educational and demonstration purposes.
