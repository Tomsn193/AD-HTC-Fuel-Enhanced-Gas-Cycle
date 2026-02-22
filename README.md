# AD-HTC Fuel-Enhanced Gas Cycle — Web App

A full-stack web application for analyzing the AD-HTC Fuel-Enhanced Gas Cycle.
Converts the original Tkinter desktop app into a deployable web application.

## Quick Start (Local)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the server
uvicorn app:app --reload --port 8000

# 3. Open in browser
# http://localhost:8000
```

## Project Structure

```
webapp/
├── app.py                  # FastAPI backend (API + static serving)
├── requirements.txt
├── templates/
│   └── index.html          # Single-page frontend (vanilla JS)
├── core/
│   └── thermodynamics.py   # Thermodynamic solver (unchanged)
└── reports/
    ├── charts.py            # Matplotlib chart generators
    └── report_gen.py        # Text/PDF report builder
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Serves the web app |
| POST | `/api/analyze` | Run cycle analysis, returns JSON + base64 charts |
| POST | `/api/report/text` | Download plain-text report |

## Deployment Options

### Option 1 — Railway (easiest)
1. Create a `Procfile`:
   ```
   web: uvicorn app:app --host 0.0.0.0 --port $PORT
   ```
2. Push to GitHub, connect to Railway, deploy.

### Option 2 — Render
1. New Web Service → connect GitHub repo
2. Build command: `pip install -r requirements.txt`
3. Start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`

### Option 3 — Fly.io
```bash
fly launch
fly deploy
```

### Option 4 — Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Option 5 — Heroku
```
Procfile: web: uvicorn app:app --host 0.0.0.0 --port $PORT
```

## Features

- **Interactive Schematic** — SVG cycle diagram updates with computed state-point T/P values after each analysis
- **h–s (Mollier) Chart** — HTC steam Rankine cycle on the saturation dome
- **T–Q̇ Chart** — Gas cycle heat exchange processes
- **State Points Tables** — All gas and steam cycle state points with full thermodynamic properties
- **KPI Dashboard** — Gas efficiency, steam efficiency, combined efficiency, work outputs
- **Text Report Download** — Full formatted engineering report

## Parameters

All CycleParameters from the original app are available as editable fields:

**Gas Cycle:** T₁, P₁, pressure ratio rₚ, T₃, η_c, η_t, η_combustion, LHV, AD boost factor

**HTC Steam Cycle:** T_boil, P_boil, T_cond, P_cond, η_pump, η_steam_turbine, mass flow ṁ
