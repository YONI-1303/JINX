# JINX

> A local AI assistant built in Python with memory, system awareness, file intelligence, web access, cybersecurity utilities, and multi-step task planning.

JINX is a lightweight local AI agent designed to run on Linux using Ollama and a local language model. It combines an AI conversation layer with controlled tools that can inspect the machine, work with files, query the web, perform basic defensive/lab security checks, and execute predefined multi-step plans.

## Features

### Local AI
- Runs through Ollama
- Uses a local model such as TinyLlama
- No cloud AI API is required for normal operation

### Memory
- Persistent user-defined memories
- Conversation history
- Persistent agent state
- Runtime data stays local

### File Intelligence
- List files recursively
- Find Python files
- Read text files
- Search files for text
- Calculate SHA-256 hashes
- Check disk usage

### System Awareness
- Operating system and kernel information
- CPU information
- RAM usage
- CPU load
- Disk usage
- System uptime
- Running processes
- Running services
- Local listening TCP ports

### Web Tools
- Web search
- Webpage fetching
- HTTP response/header inspection

### Cybersecurity Utilities
- DNS resolution
- Local/private lab TCP port scanning
- HTTP inspection
- Listening-port inspection

Port scanning is intentionally restricted to localhost/private/link-local IPv4 targets in the current implementation.

### Multi-Step Planning
JINX can execute predefined workflows such as:
- Full machine investigation
- System health checks
- Local security audits
- Private lab host investigations

## Architecture

```text
                      +--------------+
                      |     USER     |
                      +------+-------+
                             |
                             v
                      +--------------+
                      |     JINX     |
                      +------+-------+
                             |
             +---------------+---------------+
             |               |               |
             v               v               v
         +--------+      +----------+    +----------+
         | Memory |      | Planner  |    | AI Model |
         +--------+      +----+-----+    +----+-----+
                              |               |
                              v               |
                         +---------+           |
                         |  Tools  |<----------+
                         +----+----+
                              |
               +--------------+--------------+
               |              |              |
               v              v              v
            System         Files          Network
               |              |              |
               +--------------+--------------+
                              |
                         +----v-----+
                         |   Web    |
                         +----------+
```

## Project Structure

```text
JINX/
├── ai/
│   ├── context.py
│   ├── model.py
│   └── planner.py
│
├── config/
│   └── config.example.json
│
├── memory/
│   └── memory_manager.py
│
├── tools/
│   ├── __init__.py
│   ├── crypto.py
│   ├── files.py
│   ├── network.py
│   ├── security.py
│   ├── system.py
│   ├── toolbox.py
│   └── web.py
│
├── .gitignore
├── install.sh
├── main.py
└── README.md
```

## Requirements

JINX currently targets Linux systems.

You need:
- Python 3
- `pip`
- Ollama
- A local Ollama model (TinyLlama is the default in the current project)

An internet connection is required during first-time setup if Ollama and/or the model need to be installed.

## Installation

Clone the repository:

```bash
git clone https://github.com/YONI-1303/JINX.git
cd JINX
```

Make the installer executable:

```bash
chmod +x install.sh
```

Run the installer:

```bash
./install.sh
```

The installer checks the environment, creates local runtime files, checks Ollama, starts the Ollama service when possible, downloads TinyLlama when needed, and validates the Python source files.

Start JINX:

```bash
python3 main.py
```

## Quick Start

Once JINX is running:

```text
jinx> help
```

Try:

```text
jinx> how much RAM am I using?
jinx> what's my IP?
jinx> what ports are listening?
jinx> find python files
jinx> remember my project folder is /home/user/jinx
jinx> memory
jinx> investigate my machine
```

For a private lab target:

```text
jinx> investigate 192.168.56.10
```

Replace the example address with an IP belonging to your own authorized lab.

## Command Reference

### System

```text
system
resources
uptime
processes
services
disk
network
```

### Files

```text
hash <file>
files [path]
python
read <file>
search <path> <text>
```

### Web

```text
web search <query>
web fetch <url>
```

### Security

```text
dns <host>
ports <private-IP>
headers <URL>
listeners
```

### Memory

```text
memory
remember <text>
forget all
```

### Context and State

```text
history
state
clear context
clear state
```

### Planning

```text
investigate my machine
check my system
system health
security audit
investigate <private-IP>
```

## Privacy

JINX stores runtime data locally.

The following files are intentionally excluded from Git:

```text
memory/memory.json
memory/conversation.json
config/config.json
```

These files can contain personal information or local state and should not be committed to a public repository.

## Security Notes

JINX is designed around explicit tool functions rather than unrestricted shell execution.

The current security toolkit is intended for:
- Your own machine
- Localhost
- Private networks
- Authorized cybersecurity labs

The current port scanner rejects public IPv4 targets and limits the number of ports it can check.

JINX should still be used responsibly and only against systems you own or are explicitly authorized to test.

## Configuration

A safe example configuration is provided at:

```text
config/config.example.json
```

The local configuration file:

```text
config/config.json
```

is ignored by Git so users can customize their local setup without publishing machine-specific configuration.

## Troubleshooting

### Ollama connection error

Make sure the Ollama server is running:

```bash
ollama serve
```

Then verify that the model exists:

```bash
ollama list
```

If TinyLlama is missing:

```bash
ollama pull tinyllama
```

### Python syntax check

From the project directory:

```bash
python3 -m py_compile main.py ai/*.py memory/*.py tools/*.py
```

### JINX starts but a tool does not run

Test the underlying tool directly. For example:

```bash
python3 -c "from tools.toolbox import run_tool; print(run_tool('resources'))"
```

This helps separate tool problems from AI/model problems.

## Development

JINX is being developed incrementally as an agent architecture.

Current progression:

```text
Stage 1   Terminal interface
Stage 2   Local AI
Stage 3   Tool execution
Stage 4   Persistent memory
Stage 5   File intelligence
Stage 6   System awareness
Stage 7   Web access
Stage 8   Cybersecurity utilities
Stage 9   Multi-step planning
Stage 10  Conversation context and agent state
```

## Roadmap

Planned improvements include:
- Stronger semantic memory and retrieval
- Better tool routing and structured tool calls
- More robust permissions and confirmations
- More capable multi-step agent loops
- Document and PDF intelligence
- Improved web research and source handling
- Voice input/output
- A graphical interface
- Extensible plugins
- Structured logging and diagnostics
- More local-model choices
- Easier packaging and distribution

## Contributing

Ideas, bug reports, improvements, and new tools are welcome.

Before submitting changes:

```bash
python3 -m py_compile main.py ai/*.py memory/*.py tools/*.py
```

Please avoid committing:
- API keys
- Passwords
- Tokens
- Private keys
- Personal memory files
- Conversation data
- Machine-specific secrets

## License

This project currently does not declare a license.

Add a license before accepting external contributions or presenting JINX as an open-source project.
