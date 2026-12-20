# Gopichand Bagadi — Full-Stack Professional Portfolio

A responsive, business-formal portfolio built with **React + TypeScript + Vite** and a **Python FastAPI** backend.

## Project structure

```text
gopichand-portfolio-fullstack/
├── frontend/                 # React + TypeScript + Vite
│   ├── public/assets/        # Profile photo and downloadable resume
│   ├── src/App.tsx           # Portfolio sections and contact form
│   ├── src/styles.css        # Responsive corporate styling
│   ├── .env.example
│   └── package.json
└── backend/                  # Python FastAPI
    ├── app/main.py           # Health and contact API endpoints
    ├── .env.example
    └── requirements.txt
```

## Prerequisites

- Node.js 20.19+ or 22.12+ (recommended current LTS)
- npm (included with Node.js)
- Python 3.10+
- pip

Check versions:

```bash
node --version
npm --version
python --version
```

## 1. Run the FastAPI backend

Open a terminal in the project root:

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment:

**Windows PowerShell**

```powershell
.venv\Scripts\Activate.ps1
```

**Windows CMD**

```cmd
.venv\Scripts\activate.bat
```

**macOS / Linux**

```bash
source .venv/bin/activate
```

Install dependencies and start the API:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend URLs:

- API root: http://127.0.0.1:8000/
- Health check: http://127.0.0.1:8000/api/health
- Interactive Swagger docs: http://127.0.0.1:8000/docs

Contacts and graded feedback use SQLite. See section 4.

## 2. Run the React frontend

Open a **second terminal** from the project root:

```bash
cd frontend
npm install
```

Create a local environment file:

**Windows PowerShell**

```powershell
Copy-Item .env.example .env
```

**macOS / Linux**

```bash
cp .env.example .env
```

Start the development server:

```bash
npm run dev
```

Open the local URL printed by Vite, usually http://localhost:5173.

The frontend uses `VITE_API_URL` to call FastAPI. If the backend runs on a different URL, update `frontend/.env` and restart Vite.

## 3. Production build

Build the frontend:

```bash
cd frontend
npm run build
```

The optimized static site is generated in `frontend/dist/`.

Run a local production preview:

```bash
npm run preview
```

Run FastAPI in production with a process manager / deployment platform, for example:

```bash
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Set `VITE_API_URL` to the deployed API URL **before** building the frontend. Set `FRONTEND_ORIGINS` on the backend to the deployed frontend origin(s).

## 4. Contact form behavior

From the project root in separate PowerShell terminals with dependencies installed, run

    cd backend
    .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload

    cd frontend
    npm run dev -- --host 127.0.0.1

Open http://127.0.0.1:5173/#contact. Copy invitation creates text linking to #feedback. A localhost link works only on the same computer. GET /api/feedback provides submission instructions without exposing saved feedback. POST /api/contact and POST /api/feedback save private rows in backend/data/portfolio.sqlite3 on first submission. From backend, inspect locally with

    .\.venv\Scripts\python.exe -c "import sqlite3; print(sqlite3.connect('file:data/portfolio.sqlite3?mode=ro',uri=True).execute('SELECT * FROM submissions ORDER BY id DESC LIMIT 20').fetchall())"

Keep the database, backups and command output private. Times are UTC. For optional notifications copy backend/.env.example to backend/.env only if absent. Obtain STARTTLS host, port (typically 587), account username and a dedicated SMTP credential or app password from your mail provider's account or transactional email console. Set SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, authorized SMTP_FROM and OWNER_EMAIL there. Never put credentials in frontend variables, chat or Git. Restart the API. Blank host disables mail. Background delivery runs once after commit. Check notification for disabled, pending, failed or sent (SMTP acceptance only). Review failed or stuck pending rows manually.

Before public deployment add rate limiting, spam protection, HTTPS and durable private database storage.

## 5. Personal details to verify before publishing

- Confirm the LinkedIn URL and replace it if your public profile URL differs.
- Add a GitHub URL if you want it displayed; none was supplied in the resume.
- Confirm project descriptions and metrics are safe to publish and do not disclose employer/customer confidential information.
- The portfolio uses the supplied resume PDF and professional photograph under `frontend/public/assets/`.

## 6. Troubleshooting

- **Frontend cannot reach API:** make sure FastAPI is running on port 8000 and `VITE_API_URL` is correct.
- **CORS error:** set `FRONTEND_ORIGINS` to the exact frontend origin, then restart FastAPI.
- **PowerShell activation blocked:** run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate the environment.
- **Port already in use:** choose another port and update the frontend `VITE_API_URL` accordingly.

