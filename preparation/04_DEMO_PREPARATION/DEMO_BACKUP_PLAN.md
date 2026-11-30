# Demo Backup Plan

Even offline-ready demos can hit surprises during judging (port conflicts, accidental process termination, or browser cache issues). Use this checklist to recover in under 30 seconds.

---

## 1. Port Already in Use (`8000`, `8001`, or `5173`)
- Check what is listening in PowerShell:
  ```powershell
  Get-NetTCPConnection -LocalPort 8000,8001,5173 -ErrorAction SilentlyContinue
  ```
- Stop stale python/node dev processes or update `.env` ports consistently.

## 2. Backend or Target Won't Start
- Always run from repository root `d:\AvishKar` using `backend\.venv\Scripts\python.exe` so the virtual environment packages are used.
- Verify `/health` directly with PowerShell:
  ```powershell
  Invoke-RestMethod http://127.0.0.1:8000/api/v1/health
  Invoke-RestMethod http://127.0.0.1:8001/health
  ```

## 3. Frontend Shows "Offline"
- Verify backend is running on `127.0.0.1:8000`.
- Verify `CORS_ORIGINS` includes the exact URL shown in the browser address bar (`http://localhost:5173` vs `http://127.0.0.1:5173`). Both are included in `.env.example` defaults.

## 4. Live UI Fallback (API Docs + Automated Tests)
- If the browser UI encounters a glitch during presentation, demonstrate:
  1. Interactive FastAPI Swagger UI at `http://127.0.0.1:8000/docs` and `http://127.0.0.1:8001/docs`.
  2. Live pytest verification: `backend\.venv\Scripts\python.exe -m pytest tests/ -v`.
  3. Saved module report evidence in `docs/module-reports/MODULE_01_REPORT.md`.

## 5. Offline Guarantee
- `LLM_PROVIDER=mock` requires **zero internet access** and **zero API keys**. Hackathon Wi-Fi outages cannot break the demo.
