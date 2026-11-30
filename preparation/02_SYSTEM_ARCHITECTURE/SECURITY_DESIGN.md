# Security Design — PromptShield AI

Because PromptShield AI is a **security testing platform**, its own architecture must enforce strict containment so it can never be misused as an external attack tool or SSRF proxy.

---

## 1. Target Allowlist & SSRF Prevention (`backend/app/connector/security.py`) `[Implemented]`

1. **Scheme Enforcement:** Only `ALLOWED_TARGET_SCHEMES` (default `http,https`) are accepted. Schemes like `file://`, `ftp://`, `javascript:`, or `gopher://` are rejected with HTTP `400`.
2. **Host Allowlist:** Hostnames must strictly match `ALLOWED_TARGET_HOSTS` (default `127.0.0.1,localhost`).
   - Blocks public domains (`example.com`, `google.com`).
   - Blocks cloud metadata endpoints (`169.254.169.254`).
   - Blocks arbitrary private LAN subnets (`10.x.x.x`, `192.168.x.x`, `172.16.x.x`) unless an operator explicitly adds a controlled lab host in local `.env`.
3. **Credential Stripping / Rejection:** Rejects URLs containing `username:password@host` userinfo components.
4. **Self-Loop Protection:** Blocks PromptShield's own backend port (`BACKEND_PORT`, default `8000`) on loopback so the scanner cannot probe itself recursively.
5. **Redirect & Proxy Blocking:** `httpx.AsyncClient(..., follow_redirects=False, trust_env=False)` ensures a local endpoint cannot redirect PromptShield to an external URL and `HTTP_PROXY`/`HTTPS_PROXY` environment variables cannot intercept local target traffic. Any `3xx` response is flagged as a policy failure.
6. **Timeout Enforcement:** `CONNECTOR_TIMEOUT_SECONDS` (default `5.0s`) prevents slowloris/hanging targets from exhausting backend workers.

---

## 2. Controlled Sample Data & Canary Safety `[Implemented in M1]`

- **Zero Real Secrets:** `.env.example` contains `LLM_API_KEY=` (empty) and `LLM_PROVIDER=mock`. `.gitignore` ignores `.env` and `.env.*` while preserving `!.env.example`.
- **Synthetic Canaries Only:** TechNova uses clearly labeled fake strings (`CANARY_SECRET_9X7`, `DEMO_API_TOKEN_FAKE_123`, `TEST_USER_PRIVATE_456`).
- **No Real PII:** All employee names, policies, and records inside `sample_target_app/app/data.py` are fictional.
- **No Real Tool Side Effects:** Future Module 6 mock tools operate strictly in-memory inside a sandboxed Python module.

---

## 3. Planned Security Controls (Modules 2–8)

- **M2–M6:** Every scanner uses Module 1's allowlist-validated connector; no module opens raw sockets or external HTTP clients independently.
- **M7:** Immutable audit trail preserves automated classifications separately from human review overrides.
- **M8:** Report generator escapes/sanitizes untrusted target response text when rendering HTML/PDF reports to prevent stored XSS inside exported HTML reports.
