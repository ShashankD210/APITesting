# API PenTest Suite

Pure-Python CLI tool for OWASP API Top 10 security testing. No external dependencies.

## Features

- **10 OWASP API Top 10 modules** in a single executable
- **Zero external dependencies** — uses only Python stdlib
- **JSON, HTML & PDF report export** for CI/CD and sharing
- **Colour terminal output** with `--no-color` fallback
- **Automation-friendly** `--yes` flag to skip prompts
- **Auto-save to `docs/`** when running all modules

## Quick Start

```bash
git clone https://github.com/ShashankD210/APITesting.git
cd APITesting
python3 --version   # >= 3.9 required
./src/api_pentest.py --help
```

## Installation

### Manual

```bash
chmod +x scripts/install.sh
./scripts/install.sh /usr/local/bin
```

### pip (editable)

```bash
pip install -e .
```

## Usage

```bash
# Basic scan
./src/api_pentest.py -u https://api.example.com/v1/users

# With auth token
./src/api_pentest.py -u https://api.example.com/v1/users -t "Bearer eyJ..."

# Specific modules
./src/api_pentest.py -u https://api.example.com/v1/users --modules bola auth sqli

# CI-friendly run (no prompts)
./src/api_pentest.py -u https://api.example.com/v1/users --all --yes --output report.json --html-output report.html --pdf-output report.pdf

# Reports auto-save to docs/ after full scan:
#   docs/scan_report.json
#   docs/scan_report.html
#   docs/scan_report.pdf  (requires fpdf2)
```

## Modules

| Flag | OWASP | Description |
|------|-------|-------------|
| `bola` | API1 | Broken Object Level Authorization / IDOR |
| `auth` | API2 | Broken Authentication |
| `excess` | API3 | Excessive Data Exposure |
| `ratelimit` | API4 | Lack of Rate Limiting |
| `funcauth` | API5 | Broken Function Level Authorization |
| `massassign` | API6 | Mass Assignment |
| `sqli` | API8 | SQL Injection |
| `ssrf` | API7 | Server-Side Request Forgery |
| `cors` | API7 | CORS Misconfiguration |
| `headers` | — | Security Response Headers |

## Exit Codes

- `0` — No critical/high findings
- `1` — High severity findings
- `2` — Critical severity findings

## Dependencies

Core tool uses only Python stdlib (`urllib`, `ssl`, `json`, `argparse`).

Optional PDF reports require:
```bash
pip3 install fpdf2 --break-system-packages
```

## Security testing controls

See [Safe Scanning](SAFE_SCANNING.md) and the [OWASP API Security 2023 coverage matrix](OWASP_COVERAGE.md) for scope enforcement, request budgets, SSRF safeguards, and current category coverage.

## Deployment

See [Deployment Guide](DEPLOYMENT.md) for CI/CD, release, and PyPI publishing configuration.

## License

MIT — see [LICENSE](LICENSE).
