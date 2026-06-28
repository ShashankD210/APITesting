# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Project structure documentation
- `scripts/install.sh` for system-wide installation
- `tests/test_smoke.py` for automated validation
- `pyproject.toml` and packaging metadata
- `--yes` / `-y` CLI flag to skip interactive confirmation prompt
- `.gitignore` and proper project scaffolding

### Changed
- Main script renamed from `api_pentest` to `src/api_pentest.py`

### Fixed
- Body encoding handler for non-string / non-bytes types in `http_request`
- Empty query-param array guard in `test_bola` (prevented `IndexError`)

## [1.0.1] - 2026-06-12

### Fixed
- `datetime.utcnow()` → `datetime.now(timezone.utc)` for Python 3.12+ compatibility

## [1.0.0] - 2026-06-01

### Added
- Initial release with OWASP API Top 10 test modules
- Pure stdlib HTTP client (`urllib`)
- JSON report generation
- Colour terminal output
