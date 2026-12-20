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

The contact endpoint is `POST /api/contact`. Submissions are validated and appended to `backend/data/contact_messages.jsonl`.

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

The form calls `POST /api/contact` and FastAPI validates name, email and message. For this starter project, messages are saved to a local JSON Lines file at `backend/data/contact_messages.jsonl`.

**Before public deployment:** connect a real email provider (SMTP, Resend, SendGrid, etc.) or database, add rate limiting and spam protection, and configure HTTPS. A local file is suitable for development only; ephemeral hosting may not preserve it.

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

