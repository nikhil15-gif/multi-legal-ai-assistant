# LegalSaathi AI — Production Deployment Guide

A comprehensive, step-by-step production deployment guide for **LegalSaathi AI**, covering:
1. [Docker & Docker Compose (Recommended)](#1-docker--docker-compose-deployment)
2. [Cloud PaaS (Render / Railway + Vercel)](#2-cloud-paas-deployment)
3. [Ubuntu / Debian Linux VPS (systemd + Nginx + Let's Encrypt)](#3-linux-vps-systemd--nginx-deployment)
4. [Local Workstation & LAN Intranet](#4-local-workstation--lan-intranet-deployment)
5. [Database & Persistence Management](#5-database--persistence-management)
6. [Production Hardening Checklist](#6-production-hardening-checklist)

---

## Prerequisites & Architecture Overview

LegalSaathi AI consists of two primary services:
- **Backend API**: Python 3.10+ / 3.11 FastAPI running with Uvicorn on port `8000`. Handles RAG retrieval, OCR, SQLite caches, and LLM inference.
- **Frontend SPA**: React 18 + Vite + Tailwind CSS served over port `80` (or `5173` in development).

### AI Provider Strategies

| Mode | Inference Engine | Server Requirements | Best For |
|---|---|---|---|
| **Cloud Mode (Default)** | Google Gemini Flash | 1-2 vCPU, 1-2 GB RAM (No GPU) | Free / Low-cost cloud servers (Render, Railway, VPS) |
| **Offline On-Premise Mode** | Local Ollama (`llama3.1:latest`) | 4+ vCPU, 8-16 GB RAM (NVIDIA GPU recommended) | 100% data privacy, air-gapped environments |
| **Dual Engine** | Gemini (Primary) + Ollama (Fallback) | Scaled VPS / Workstation | Highest reliability & uptime |

---

## 1. Docker & Docker Compose Deployment

*Recommended for single VPS (DigitalOcean, Linode, AWS EC2, Hetzner, GCP Compute Engine).*

### Step 1: Clone Repository & Configure Environment

```bash
git clone https://github.com/nikhil15-gif/multi-legal-ai-assistant.git
cd multi-legal-ai-assistant

# Create backend environment file
cp backend/.env.example backend/.env
```

Edit `backend/.env` to provide your Google Gemini API key:
```env
DEFAULT_AI_PROVIDER=gemini
GEMINI_API_KEY=your_actual_gemini_api_key_here
HOST=0.0.0.0
PORT=8000
```

### Step 2: Launch via Docker Compose

#### Standard Cloud AI Mode (Lightweight, ~500MB RAM):
```bash
docker compose up -d --build
```

#### On-Premise Offline AI Mode (Includes local Ollama container):
```bash
docker compose --profile local-ai up -d --build

# Pull LLaMA 3.1 inside the container
docker exec -it legalsaathi-ollama ollama pull llama3.1:latest
```

### Step 3: Verify Running Services

```bash
# Check running containers
docker compose ps

# Inspect backend logs
docker compose logs -f backend

# Test health check endpoint
curl -s http://localhost:8000/api/ai/status
```

Access the frontend in your browser at `http://your_server_ip` or `http://localhost`.

---

## 2. Cloud PaaS Deployment

*Best for zero-maintenance and zero-infrastructure management.*

### A. Backend on Render.com

1. Push your repository to **GitHub**.
2. Log into [Render.com](https://render.com) and click **New + $\rightarrow$ Web Service**.
3. Connect your GitHub repository:
   - **Root Directory**: `backend`
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. In **Environment Variables**, add:
   - `DEFAULT_AI_PROVIDER`: `gemini`
   - `GEMINI_API_KEY`: `your_gemini_api_key`
   - `HOST`: `0.0.0.0`
5. *(Optional)* Add a **Persistent Disk** mounted at `/app/data` (1 GB) to preserve SQLite caches across redeployments.
6. Click **Deploy**. Note your service URL (e.g., `https://legalsaathi-api.onrender.com`).

---

### B. Frontend on Vercel

1. Log into [Vercel.com](https://vercel.com) and click **Add New $\rightarrow$ Project**.
2. Select your repository:
   - **Framework Preset**: `Vite`
   - **Root Directory**: `frontend`
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`
3. Under **Environment Variables**, add:
   - `VITE_API_URL`: `https://legalsaathi-api.onrender.com/api` (your backend Render URL)
4. Click **Deploy**. Your frontend is now live with automatic global CDN and SSL.

---

## 3. Linux VPS (systemd + Nginx) Deployment

*Best for dedicated Ubuntu 22.04 / 24.04 LTS servers.*

### Step 1: Install System Dependencies

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3-pip python3-venv git nginx certbot python3-certbot-nginx \
    tesseract-ocr tesseract-ocr-hin tesseract-ocr-kan tesseract-ocr-tam \
    tesseract-ocr-tel tesseract-ocr-ben tesseract-ocr-mar
```

### Step 2: Clone and Setup Backend Virtual Environment

```bash
cd /var/www
sudo git clone https://github.com/nikhil15-gif/multi-legal-ai-assistant.git legalsaathi
cd /var/www/legalsaathi/backend

sudo python3 -m venv venv
sudo ./venv/bin/pip install --upgrade pip
sudo ./venv/bin/pip install -r requirements.txt

# Setup production environment
sudo cp .env.example .env
sudo nano .env  # Add your GEMINI_API_KEY
```

### Step 3: Configure systemd Service for Backend

Create `/etc/systemd/system/legalsaathi-backend.service`:

```ini
[Unit]
Description=LegalSaathi AI FastAPI Backend Service
After=network.target

[Service]
Type=simple
User=www-data
Group=www-data
WorkingDirectory=/var/www/legalsaathi/backend
Environment="PATH=/var/www/legalsaathi/backend/venv/bin"
ExecStart=/var/www/legalsaathi/backend/venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 2

Restart=always
RestartSec=5s

[Install]
WantedBy=multi-user.target
```

Enable and start the service:
```bash
sudo chown -R www-data:www-data /var/www/legalsaathi
sudo systemctl daemon-reload
sudo systemctl enable legalsaathi-backend
sudo systemctl start legalsaathi-backend
sudo systemctl status legalsaathi-backend
```

### Step 4: Build and Deploy Frontend

```bash
cd /var/www/legalsaathi/frontend
sudo apt install -y nodejs npm
sudo npm install -g n
sudo n 20  # Ensure Node 20+

npm install
npm run build
```

### Step 5: Configure Nginx Reverse Proxy

Create `/etc/nginx/sites-available/legalsaathi`:

```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    # Frontend Static Files
    root /var/www/legalsaathi/frontend/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    # Backend API Proxy
    location /api/ {
        proxy_pass http://127.0.0.1:8000/api/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;
    }
}
```

Enable site and acquire SSL certificate:
```bash
sudo ln -s /etc/nginx/sites-available/legalsaathi /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Obtain free SSL certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

---

## 4. Local Workstation & LAN Intranet Deployment

*Best for office, university lab, or intranet demonstrations.*

### Windows One-Click Launch:
Double-click `run_windows.bat` or execute:
```cmd
run_windows.bat
```

### macOS / Linux One-Click Launch:
```bash
chmod +x run_mac.sh
./run_mac.sh
```

### Accessing across LAN (Wi-Fi / Office Network):
The Vite dev server binds to `0.0.0.0`. Look for the Network IP in terminal output:
```text
➜  Local:   http://localhost:5173/
➜  Network: http://192.168.0.220:5173/
```
Any phone, tablet, or PC on the same Wi-Fi network can open `http://192.168.0.220:5173/`.

---

## 5. Database & Persistence Management

LegalSaathi AI stores persistent application data in `backend/data/`:

| Database File | Purpose | Backup Priority |
|---|---|---|
| `response_cache.db` | Exact & Semantic Query Answers Cache ($\sim 1\text{ms}$ recall) | High |
| `feedback.db` | User ratings, reviews, and bug feedback | High |
| `consultations.db` | Lawyer consultation bookings & NALSA requests | Critical |

### Automated Daily Backup Script (Cron)
```bash
#!/bin/bash
BACKUP_DIR="/var/backups/legalsaathi"
mkdir -p $BACKUP_DIR
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")

sqlite3 /var/www/legalsaathi/backend/data/response_cache.db ".backup '$BACKUP_DIR/response_cache_$TIMESTAMP.db'"
sqlite3 /var/www/legalsaathi/backend/data/feedback.db ".backup '$BACKUP_DIR/feedback_$TIMESTAMP.db'"
sqlite3 /var/www/legalsaathi/backend/data/consultations.db ".backup '$BACKUP_DIR/consultations_$TIMESTAMP.db'"

# Keep only last 14 days
find $BACKUP_DIR -name "*.db" -mtime +14 -exec rm {} \;
```

---

## 6. Production Hardening Checklist

- [ ] **HTTPS / TLS Enabled**: Ensure all traffic is encrypted over SSL via Nginx or Cloudflare.
- [ ] **Environment Secret Isolation**: Never commit `.env` containing `GEMINI_API_KEY` to public Git repositories.
- [ ] **Tesseract OCR Languages**: Ensure Indic language packs (`tesseract-ocr-hin`, `tesseract-ocr-kan`, etc.) are installed on the host.
- [ ] **Process Supervision**: Ensure systemd or Docker container `restart: unless-stopped` is enabled for auto-recovery.
- [ ] **CORS Restriction**: In `backend/app/main.py`, restrict `allow_origins` to your production domain name instead of `["*"]`.
- [ ] **Cache Stats Health Check**: Monitor `GET /api/cache/stats` periodically to review hit ratio % and saved compute latency.
