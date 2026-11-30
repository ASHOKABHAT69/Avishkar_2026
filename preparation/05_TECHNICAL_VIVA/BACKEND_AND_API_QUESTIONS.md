# Technical Viva — Backend & API Questions

### Q1 (Beginner): Why did you choose FastAPI for both PromptShield's backend and TechNova?
**Answer:** FastAPI provides automatic data validation with Pydantic, clean async HTTP support, fast development speed, and built-in interactive OpenAPI documentation at `/docs`, which makes debugging and API demos effortless.

### Q2 (Intermediate): Why does `POST /api/v1/targets` leave `connection_status` as `"untested"` instead of immediately saying `"connected"`?
**Answer:** Because saving a target's URL in the database only verifies URL syntax and security policy—not that the server is alive. PromptShield only sets `connection_status = "connected"` after `POST /api/v1/targets/{target_id}/test-connection` completes a real HTTPX `/health` probe against the target.

### Q3 (Intermediate): Why did you use `HTTPX` with `follow_redirects=False` instead of Python's `requests` library?
**Answer:** HTTPX supports async FastAPI endpoints cleanly, offers granular timeouts, and setting `follow_redirects=False` prevents a target endpoint from returning a `302` redirect to an external website or cloud metadata IP (`169.254.169.254`) to bypass our host allowlist.

### Q4 (Intermediate): How does `test-connection` handle an offline or slow target without crashing the backend?
**Answer:** `backend/app/connector/service.py` catches `httpx.TimeoutException` (recording status `"timeout"`), `httpx.ConnectError` / `httpx.RequestError` (recording `"unreachable"`), and unexpected HTTP status codes or invalid JSON (recording `"error"`), saving `last_error` and `last_checked_at` to SQLite and returning structured diagnostics to the UI.

### Q5 (Advanced): How do you prevent SSRF (Server-Side Request Forgery) in the Target Connector?
**Answer:** `validate_target_url()` in `backend/app/connector/security.py` enforces four layers: (1) scheme allowlist (`http`/`https` only), (2) embedded credential rejection (`user:pass@`), (3) strict hostname allowlist (`ALLOWED_TARGET_HOSTS`, defaulting to `127.0.0.1,localhost`), and (4) self-loop protection blocking PromptShield's own backend port (`8000`), paired with `follow_redirects=False` at request time.
