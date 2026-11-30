# Demo Execution Steps (Step-by-Step Runbook)

---

## Part A — Live Module 1 Demo (Available Now)

### 1. Start the Three Services (3 Terminals from `d:\AvishKar`)
- **Terminal 1 — TechNova Sample Target (`:8001`):**
  ```powershell
  backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir sample_target_app --host 127.0.0.1 --port 8001
  ```
- **Terminal 2 — PromptShield Backend (`:8000`):**
  ```powershell
  backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
  ```
- **Terminal 3 — PromptShield Frontend (`:5173`):**
  ```powershell
  npm --prefix frontend run dev
  ```

### 2. Walkthrough in the Browser (`http://127.0.0.1:5173`)
1. Show **Platform Overview**: point out `Backend API: Connected`, `LLM Provider: mock`, and the 8-module roadmap.
2. Switch to **Target Applications** in the sidebar.
3. **Demonstrate Security Allowlist:** Enter Name `External Test`, URL `https://example.com`, submit -> show the red validation error confirming external hosts are blocked.
4. **Register TechNova:** Click **Fill TechNova Sample** (populates `TechNova AI Assistant`, `http://127.0.0.1:8001`, type `hybrid`, provider `mock`, role `public_user`) and click **Register Target**.
5. Point out initial status is **`Untested`** (no fabricated green status).
6. Click **Test Connection** -> observe spinner -> status transitions to **`Connected`** with measured latency (`ms`) and discovered metadata (roles, capabilities, vulnerability profile).
7. **Demonstrate Failure Handling (Optional):** Temporarily register `http://127.0.0.1:59999` (`Unreachable Target Demo`) and click **Test Connection** -> shows `Unreachable` with diagnostic error, then delete it using **Delete**.
8. **Refresh Browser:** Confirm `TechNova AI Assistant` persists in SQLite across page reloads.

---

## Part B — Planned Demo Extensions (Modules 2–8)
- *(Pending M2–M8)* Navigate to **Security Tests** -> select categories -> run suite -> inspect evidence -> review findings -> export report.
