# Technical Viva — Challenges & Engineering Trade-offs

### 1. Deterministic Mock LLM vs. Live Cloud LLM Dependency
- **Challenge:** Live cloud LLM APIs introduce rate limits, costs, non-deterministic replies, and demo failures on poor Wi-Fi.
- **Trade-off:** We defaulted `LLM_PROVIDER=mock` in TechNova using deterministic rule-based simulation while keeping provider configuration extensible (`mock`, `huggingface`, `openai_compatible`).
- **Why it works:** Judges see reliable, reproducible security tests offline, and teams can still plug in real local/cloud models later.

### 2. Strict URL Allowlist vs. Open Target URLs
- **Challenge:** Security scanners often let users type any URL—which turns the scanner into an SSRF risk if deployed on a shared network.
- **Trade-off:** We restricted targets via `ALLOWED_TARGET_HOSTS` (`127.0.0.1,localhost`) and disabled HTTP redirects (`follow_redirects=False`).
- **Why it works:** Enforces our ethical constraint ("controlled targets only") in code, not just in documentation.

### 3. Separate Process Target (`sample_target_app`) vs. Single Monolith
- **Challenge:** Running two FastAPI servers (`8000` and `8001`) plus Vite (`5173`) requires three startup commands instead of one.
- **Trade-off:** Worth the extra terminal because it proves PromptShield evaluates black-box/gray-box targets over real HTTP rather than cheating with direct Python imports.

### 4. Incremental Module Delivery vs. Building Everything at Once
- **Challenge:** Building all 8 modules simultaneously risks broken integration and unverified claims.
- **Trade-off:** Implementing, testing, and documenting one module at a time ensures every reported feature actually runs and passes automated tests.
