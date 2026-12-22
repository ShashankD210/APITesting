# Scanner modules, scope and evidence

The original CLI entry point remains `src/api_pentest.py` for compatibility. Reusable, independently testable primitives now live in `src/apipentest/`:

- `scope.py`: strict authorization manifest parsing and origin/path/method/request-budget policy.
- `checks.py`: pure security predicates for API1–API5, API6 business-flow replay and API10 upstream schema validation.
- `evidence.py`: secret sanitization, chained finding evidence and report verification.
- `history.py`: optional SQLite assessment history.

The scanner applies the authorization policy to each outbound request and redirect. When no manifest is supplied, it retains a compatibility mode restricted to the exact target origin and configured safe methods; a signed manifest is strongly recommended for every assessment.

The existing network test routines remain in the CLI module and should be migrated into API-specific modules in a subsequent refactor. The new predicates are not a substitute for application-specific authorization contracts or full OWASP coverage.
