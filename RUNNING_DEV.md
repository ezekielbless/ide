# Running Frontend and Backend Concurrently

This project is now configured to run both the frontend and backend simultaneously using `concurrently`.

## Quick Start

### Run Both Frontend and Backend Together

```bash
npm run dev
```

This will start:
- **Backend** (Python Flask/FastAPI) on its default port
- **Frontend** (Vite/React) on its default port (usually http://localhost:5173)

### Run with Colored Output (Recommended)

```bash
npm run dev:verbose
```

This provides color-coded output with labels:
- 🔵 **BACKEND** - Blue output for backend logs
- 🟣 **FRONTEND** - Magenta output for frontend logs

## Individual Commands

If you need to run them separately:

```bash
# Frontend only
npm run frontend

# Backend only
npm run backend
```

## Available Scripts

| Script | Description |
|--------|-------------|
| `npm run dev` | Run both frontend and backend concurrently |
| `npm run dev:verbose` | Run both with colored, labeled output |
| `npm run frontend` | Run only the frontend (Vite dev server) |
| `npm run backend` | Run only the backend (Python app) |
| `npm run install:all` | Install frontend dependencies |

## Prerequisites

Make sure you have:
- ✅ Node.js (>=16.0.0) and npm (>=8.0.0) installed
- ✅ **Zeek conda environment** activated with Python dependencies installed
- ✅ Frontend dependencies installed (`cd frontend && npm install`)

> **Note**: The backend automatically activates the `zeek` conda environment before starting the Flask server.

## Troubleshooting

**If the backend doesn't start:**
- Ensure Python dependencies are installed: `cd backend && pip install -r requirements.txt`
- Check that `app.py` exists in the backend folder

**If the frontend doesn't start:**
- Install frontend dependencies: `cd frontend && npm install`
- Check that `package.json` exists in the frontend folder

**To stop both servers:**
- Press `Ctrl+C` in the terminal running the dev command
