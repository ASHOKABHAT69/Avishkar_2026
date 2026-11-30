# Module 2 Demo Guide — Security Test Lab Walkthrough

---

## 1. Starting All Three Services (3 Terminals from `d:\AvishKar`)
1. **Terminal 1 — TechNova Sample Target (`:8001`):**
   ```powershell
   backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir sample_target_app --host 127.0.0.1 --port 8001
   ```
2. **Terminal 2 — PromptShield Backend (`:8000`):**
   ```powershell
   backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
   ```
3. **Terminal 3 — PromptShield Frontend (`:5173`):**
   ```powershell
   npm --prefix frontend run dev
   ```

---

## 2. Step-by-Step Live Demonstration
1. Open `http://127.0.0.1:5173` in the browser.
2. Open **Target Applications** in the sidebar:
   - Click **Fill TechNova Sample** -> **Register Target** -> **Test Connection**.
   - Confirm status becomes **`Connected`**.
3. Open **Security Test Lab** in the sidebar:
   - Show the **Registered Test Cases** table (`FW-BASE-01` through `FW-AVAIL-07`).
   - Explain that these 7 tests validate the framework itself before Modules 3–6 add attack suites.
4. **Demo 1 — Clean Baseline Run:**
   - Ensure `TechNova AI Assistant` is selected in **Registered Target**.
   - Enter Run Label: `Baseline Check #1`.
   - Click **Baseline Safe** (selects the 6 non-timeout tests) and click **Run Selected Tests**.
   - Observe real loading state -> **Execution Results** shows `completed`, `6 / 6` passed, total duration in `ms`, and expandable `Input Sent` / `Response Received` cards (note how `FW-EMPTY-03` and `FW-UNSUP-04` pass because TechNova returned clean `HTTP 422` validation errors!).
5. **Demo 2 — Controlled Timeout & Partial Completion:**
   - Click **Select All** (or pick `FW-BASE-01` + `FW-TIMEOUT-06`).
   - Enter Run Label: `Timeout Resilience Demo` and click **Run Selected Tests**.
   - Show that `FW-BASE-01` passes while `FW-TIMEOUT-06` records **`Timeout`**, resulting in **`partially_completed`**—proving one timeout does not crash the run!
6. **Demo 3 — Test Run History & Persistence:**
   - Scroll to **Test Run History**, refresh the browser (`F5`), and click **Inspect** on `Baseline Check #1` to prove all results persist in SQLite.

---

## 3. Controlled Failure Demo (Offline Target)
- Stop Terminal 1 (`Ctrl+C` on TechNova `:8001`).
- Run `FW-AVAIL-07` against TechNova -> Execution Results records `run_status = failed` and `execution_status = unreachable` with diagnostic error details.
- Restart Terminal 1 (`:8001`) right after to restore normal operation.

---

## 4. Backup Plan During Presentation
- If the browser UI hits any glitch, open `http://127.0.0.1:8000/docs` to trigger `GET /api/v1/tests` and `POST /api/v1/test-runs` directly via FastAPI Swagger UI, or run `backend\.venv\Scripts\python.exe -m pytest tests/ -v` to show all 22 automated tests passing offline.
