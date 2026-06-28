# API PenTest Suite — Implementation Document

## Overview

A pure-Python CLI tool for OWASP API Top 10 security testing. No external dependencies required.

## Architecture

```
api_pentest
├── Color helpers (C class, supports_color(), color())
├── Logging helpers (log_info, log_run, log_ok, log_warn, log_finding, log_section)
├── HTTP helper (http_request) - urllib based
├── Test modules
│   ├── test_bola()           - API1: Broken Object Level Authorization
│   ├── test_auth()           - API2: Broken Authentication
│   ├── test_excessive_data() - API3: Excessive Data Exposure
│   ├── test_rate_limiting()  - API4: Rate Limiting
│   ├── test_function_auth()  - API5: Function Level Auth
│   ├── test_mass_assignment() - API6: Mass Assignment
│   ├── test_sqli()         - API8: SQL Injection
│   ├── test_ssrf()         - API7: SSRF
│   ├── test_cors()         - API7: CORS Misconfiguration
│   └── test_security_headers() - Security Headers
├── Module registry (MODULES dict)
├── Report generation (print_summary, save_report)
└── CLI (argparse, main())
```

## Test Modules

| Module | OWASP # | Tests Performed |
|--------|---------|-----------------|
| bola | API1 | IDOR via path param manipulation, query param enumeration |
| auth | API2 | Auth bypass (no auth headers), JWT alg:none, admin path discovery |
| excess | API3 | Sensitive field detection (password, token, ssn, etc.) |
| ratelimit | API4 | 20 rapid requests, 429 detection |
| funcauth | API5 | Privilege escalation via PUT/DELETE/PATCH methods |
| massassign | API6 | Injection of privileged fields (isAdmin, role, admin) |
| sqli | API8 | Query/body param injection, SQL error signatures |
| ssrf | API7 | URL parameter SSRF with internal endpoints |
| cors | API7 | Arbitrary origin reflection, credential checks |
| headers | Security | HSTS, X-Frame-Options, CSP, Referrer-Policy, etc. |

## Version Notes

- 1.0.1 - Fixed: `datetime.utcnow()` → `datetime.now(timezone.utc)` for Python 3.12+ compatibility

## Exit Codes

- `0` - No critical/high findings
- `1` - High severity findings found
- `2` - Critical severity findings found
- `127` - Command not found (executable issue)

## Usage

```bash
# Basic scan
./src/api_pentest.py -u https://api.example.com/v1/users

# With auth token
./src/api_pentest.py -u https://api.example.com/v1/users -t "Bearer eyJ..."

# Specific modules
./src/api_pentest.py -u https://api.example.com/v1/users --modules bola auth sqli

# Save report
./src/api_pentest.py -u https://api.example.com/v1/users --all --output report.json
```

## Dependencies

None. Uses only Python stdlib:
- `argparse` - CLI parsing
- `urllib` - HTTP requests
- `ssl` - HTTPS support
- `json` - JSON handling
- `base64` - JWT manipulation

## Executable

The script is a standalone Linux executable:

```bash
# Made executable (chmod +x src/api_pentest.py)
# No API key required

./src/api_pentest.py -u https://target --all
```

Uses `#!/usr/bin/env python3` shebang for direct execution.