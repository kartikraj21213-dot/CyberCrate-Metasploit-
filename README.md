# CyberCrate

**Version:** 1.0.0
**Codename:** Project Genesis
**Type:** Defensive Security Framework
**Runtime:** Python 3.12+

CyberCrate is a lightweight, modular, terminal-first framework for defensive security auditing, system monitoring, and security education.

## Features

- Interactive command-line interface
- Modular architecture for defensive security tools
- Plugin discovery and management
- SQLite-based assessment database
- Centralized application logging
- System health diagnostics
- Windows security auditing modules
- SHA-256 file integrity monitoring
- Backup integrity verification
- Security checklist tracking
- Automated tests and module documentation

## System Requirements

- Windows 10 or Windows 11
- Python 3.12 or newer
- PowerShell
- Internet connection only when installing dependencies or using features that require it

## Installation

Clone or download the project, then open PowerShell in the project directory.

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Launch

Start CyberCrate:

```powershell
python .\app\main.py
```

The interactive terminal prompt is:

```text
cc >
```

## Available Commands

| Command | Purpose |
|---|---|
| `help` | Display available commands |
| `version` | Display framework version |
| `info` | Display framework information |
| `status` | Display framework status |
| `check` | Run system diagnostics |
| `modules` | List discovered modules |
| `module_info` | Display module information |
| `search_modules` | Search the module library |
| `module_categories` | Display module categories |
| `run` | Run a selected module |
| `plugins` | List discovered plugins |
| `plugin_info` | Display plugin information |
| `db_status` | Display database status |
| `db_add` | Add an assessment record |
| `db_list` | List assessment records |
| `db_close` | Close an assessment record |
| `logs` | Review application logs |
| `config` | Display configuration |
| `disk_info` | Display disk information |
| `generate_docs` | Generate module documentation |
| `history` | Display command history |
| `date` | Display current date |
| `clear` | Clear the terminal |
| `exit` | Exit CyberCrate |

Use `help` inside CyberCrate for the current command syntax.

## Project Structure

```text
CyberCrate/
├── app/          # Application entry point and CLI
├── build/        # Build-related files
├── config/       # Framework configuration
├── core/         # Core framework components
├── database/     # SQLite database manager
├── data/         # Local application data
├── docs/         # Generated documentation
├── logs/         # Application logs
├── modules/
│   ├── analysis/ # Defensive analysis modules
│   ├── auxiliary/# Supporting modules
│   └── scanner/  # Scanner module category
├── plugins/      # Plugin library
├── reports/      # Generated audit reports
├── tests/        # Automated tests
├── web/          # Future web interface
├── README.md
└── requirements.txt
```

## Testing

Run the automated test suite:

```powershell
python -m unittest discover -s tests -v
```

Check Python syntax:

```powershell
python -m compileall -q app core modules plugins database tests
```

Run framework diagnostics from the CyberCrate prompt:

```text
check
```

## Reports and Data

CyberCrate stores application data locally.

- `data/` contains application data and the SQLite database.
- `logs/` contains application logs.
- `reports/` contains generated audit reports.
- `docs/` contains generated module documentation.

Review reports before sharing them because they may contain system and device information.

## Security and Responsible Use

CyberCrate is designed for authorized defensive security auditing, education, and system analysis.

- Use it only on systems you own or are authorized to assess.
- Review audit findings before making system configuration changes.
- Install only trusted plugins.
- Protect database files, logs, and generated reports.
- Do not treat automated audit results as a complete security certification.

## Roadmap

- Improve defensive auditing modules
- Expand automated testing
- Improve reporting and documentation
- Develop an Android-compatible browser interface
- Explore a portable USB distribution
- Work toward a distribution package below 600 MB

## Project Status

CyberCrate 1.0.0 — Project Genesis

The terminal framework, module discovery, plugin discovery, database, logging, and system diagnostics are implemented. Additional testing and packaging work remain.

---
Built for defensive security learning and system auditing.
