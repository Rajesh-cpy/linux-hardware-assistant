
# Local Linux Hardware Q&A Assistant

A Python-based AI assistant that answers natural-language questions about a Linux system's hardware using verified system information and a locally running LLM.

Instead of manually checking terminal commands, users can ask questions such as:

- What processor does my system have?
- How many CPU cores are available?
- How much RAM is installed?
- What storage devices are connected?
- Which GPU is detected?
- What motherboard and BIOS information is available?

## Features

- **Natural-language interaction:** Ask hardware-related questions in plain English.
- **Local LLM integration:** Uses Ollama with Qwen 2.5 3B.
- **Tool-based architecture:** Selects from predefined hardware inspection tools.
- **Secure command execution:** Uses command allowlisting, argument validation, timeouts, and `shell=False`.
- **Hardware information:** Collects CPU, RAM, storage, GPU, motherboard, BIOS, and memory-module details.
- **Structured data validation:** Uses Pydantic schemas to validate collected hardware information.
- **Conversation memory:** Supports multi-turn follow-up questions.
- **Hardware caching:** Caches collected information to reduce repeated system queries.
- **WSL2 support:** Includes Windows host hardware information retrieval where supported.
- **Fallback routing:** Uses keyword-based routing if LLM-based tool selection fails.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| Ollama | Local LLM runtime |
| Qwen 2.5 3B | Hardware question understanding and responses |
| Pydantic | Data validation |
| psutil | System information |
| Rich | Terminal interface |
| Linux utilities | Hardware inspection |
| Pytest | Automated testing |

## Project Structure

```text
linux-hardware-assistant/
├── agent/
│   ├── assistant.py
│   ├── llm.py
│   ├── memory.py
│   ├── prompt.py
│   ├── response.py
│   └── router.py
├── core/
│   ├── executor.py
│   ├── parser.py
│   └── schemas.py
├── tools/
│   ├── cpu.py
│   ├── memory.py
│   ├── storage.py
│   ├── gpu.py
│   ├── motherboard.py
│   └── registry.py
├── tests/
├── utils/
├── app.py
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.11+
- Linux or Ubuntu under WSL2
- Ollama
- Qwen 2.5 3B model
- Required Linux utilities: `lscpu`, `lsblk`, `free`, `lspci`, and `dmidecode`

## Installation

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

### 4. Install and start Ollama

Install Ollama using its official Linux installation instructions:

https://ollama.com/download

Download the model:

```bash
ollama pull qwen2.5:3b
```

Make sure the Ollama service is running.

### 5. Run the application

```bash
python app.py
```

## Running Tests

Run the automated test suite:

```bash
pytest -v
```

## Security Approach

Security is an important part of this project.

- The LLM can select only predefined tool names.
- Arbitrary shell commands are never generated or executed by the LLM.
- System commands use fixed executable paths and argument lists.
- Subprocess execution uses `shell=False`.
- Command timeouts prevent indefinite execution.
- Hardware data is validated before being passed to the response generator.
- The application is designed to run without requiring the entire process to execute as root.

## Environment Notes

This project was developed and tested in Ubuntu 24.04 under WSL2.

Hardware information exposed through WSL2 can differ from information available directly on a physical Linux installation. Some physical hardware details may therefore be unavailable or reported as virtual devices.

## Future Improvements

- Add a graphical user interface.
- Support additional Linux hardware sensors.
- Improve hardware-data visualization.
- Add more comprehensive hardware compatibility checks.
- Support additional local LLM models.

## Author

**Rajesh**

- GitHub: https://github.com/Rajesh-cpy
- Portfolio: https://portfolio-q81q.vercel.app/
