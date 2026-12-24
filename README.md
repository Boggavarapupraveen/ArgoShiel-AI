# AgroShield AI — Intelligent Crop Pest Detection and Management System

**Detect Smart. Protect Crops. Grow Better.**

Unknown-Aware Crop Pest Detection on Edge Devices Using Lightweight Deep Learning (YOLOv8n + Prototype Feature-Distance Rejection + Multilingual RAG AgroBot).

## Architecture Overview

```mermaid
flowchart LR
    A[Farmer / Camera / Edge Device] --> B[FastAPI REST & WebSocket Backend]
    B --> C[YOLOv8n + Unknown Rejection]
    C -->|Known Pest| D[ICAR IPM & CIB&RC Gate]
    C -->|Unknown / Uncertain| E[Expert Consultation Queue]
    B --> F[AgroBot RAG Assistant]
    B --> G[(PostgreSQL / SQLite)]
```

## Quick Start (Local Development)

### 1. Environment Setup
Copy `.env.example` to `.env` and configure your keys (`OPENROUTER_API_KEY`, `JWT_SECRET_KEY`, `DATABASE_URL`).

### 2. Backend (FastAPI)
```powershell
.\.venv\Scripts\uvicorn.exe backend.app.main:app --reload --port 8000
```
Swagger API docs: `http://127.0.0.1:8000/docs`

### 3. Frontend (React + Vite + Tailwind)
```powershell
cd frontend
npm run dev
```
App URL: `http://localhost:5173`

### 4. Docker Compose (Full Stack + PostgreSQL)
```powershell
docker compose up --build
```

## Demonstration Mode Notice
When trained YOLOv8n weights (`machine_learning/weights/yolov8n_agroshield.pt`) are not yet present, the backend runs in an explicitly labeled **Demonstration Mode** using OpenCV contour proposals. No model accuracy or pesticide labels are fabricated.

## Training & Evaluation Commands
```powershell
python machine_learning/scripts/prepare_dataset.py --source-images <dir> --source-labels <dir>
python machine_learning/scripts/validate_labels.py
python machine_learning/scripts/train.py --epochs 100 --imgsz 640 --batch 16
python machine_learning/scripts/export_model.py --weights machine_learning/weights/yolov8n_agroshield.pt
```
