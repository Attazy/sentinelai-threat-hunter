# 🛡️ SentinelAI Threat Hunter

**AI-Powered Cybersecurity Threat Detection System** - Real-time threat monitoring with Machine Learning

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18.2+-blue.svg)](https://react.dev/)

> **AI-powered threat detection platform** yang mendeteksi 7+ jenis serangan cyber secara real-time menggunakan Machine Learning, dilengkapi dengan dashboard interaktif dan MITRE ATT&CK mapping.

## ✨ Features

- 🤖 **ML-Powered Detection** - Isolation Forest untuk anomaly detection
- 🎯 **7+ Attack Types** - SQL Injection, XSS, Brute Force, Port Scan, Command Injection, DDoS, Malware
- 📊 **Live Dashboard** - Real-time monitoring dengan React + Vite
- 🗺️ **MITRE ATT&CK** - Framework mapping untuk setiap threat
- 🔍 **Investigation Modal** - Deep dive analysis per threat
- 📈 **85%+ Detection Rate** - High accuracy threat classification
- ⚡ **Fast API** - FastAPI backend dengan WebSocket support

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Git

### ⚡ One-Command Start

#### Windows:
```powershell
# Clone & start
git clone https://github.com/yourusername/sentinelai-threat-hunter.git
cd sentinelai-threat-hunter

# Setup dependencies (pertama kali saja)
python -m venv .venv
.\.venv\Scripts\activate
pip install -r backend/requirements.txt
cd frontend
npm install
cd ..

# Start system (setiap kali)
.\start-system.ps1
```

#### Linux/Mac:
```bash
# Clone & start
git clone https://github.com/yourusername/sentinelai-threat-hunter.git
cd sentinelai-threat-hunter

# Setup dependencies (pertama kali saja)
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cd frontend
npm install
cd ..

# Start system (setiap kali)
chmod +x *.sh
./start-system.sh
```

**Dashboard**: Otomatis buka di http://localhost:3000 🚀

---

## 📦 Requirements

### Backend (Python):
Install dengan: `pip install -r backend/requirements.txt`

**Core Libraries:**
- `fastapi==0.104.1` - Web framework
- `uvicorn==0.24.0` - ASGI server
- `scikit-learn==1.3.2` - Machine Learning
- `pandas==2.1.3` - Data manipulation
- `numpy==1.26.2` - Numerical computing
- `websockets==12.0` - Real-time communication

**Full list**: Lihat `backend/requirements.txt`

### Frontend (Node.js):
Install dengan: `npm install`

**Dependencies:**
- `react==18.2.0` - UI framework
- `vite==5.4.21` - Build tool
- `axios` - HTTP client
- `recharts` - Charts/visualizations

**Full list**: Lihat `frontend/package.json`

---

## 🎮 Commands

| Action | Windows | Linux/Mac |
|--------|---------|-----------|
| **Start** | `.\start-system.ps1` | `./start-system.sh` |
| **Stop** | `.\stop-system.ps1` | `./stop-system.sh` |
| **Restart** | `.\restart-system.ps1` | `./restart-system.sh` |

**Access Points:**
- 🎯 Dashboard: http://localhost:3000
- 🔌 API: http://localhost:8000
- 📚 API Docs: http://localhost:8000/docs

---

## 🐳 Docker (Optional)

```bash
docker-compose -f docker/docker-compose.yml up -d
```

---

## 🏗️ Tech Stack

### Test Attack Simulations

**Windows:**
```powershell
# Brute Force
Invoke-RestMethod -Uri "http://localhost:8000/api/logs/ingest" -Method Post -ContentType "application/json" -Body '{"source_ip":"192.168.1.100","message":"Failed login","action":"auth","user":"admin","attempts":15}'

# SQL Injection
Invoke-RestMethod -Uri "http://localhost:8000/api/logs/ingest" -Method Post -ContentType "application/json" -Body '{"source_ip":"10.0.0.50","message":"UNION SELECT password","action":"web","user":"hacker","attempts":1}'

# View stats
Invoke-RestMethod -Uri "http://localhost:8000/api/stats" -Method Get
```

**Linux/Mac:**
```bash
# Brute Force
curl -X POST http://localhost:8000/api/logs/ingest -H "Content-Type: application/json" \
  -d '{"source_ip":"192.168.1.100","message":"Failed login","action":"auth","user":"admin","attempts":15}'

# SQL Injection  
curl -X POST http://localhost:8000/api/logs/ingest -H "Content-Type: application/json" \
  -d '{"source_ip":"10.0.0.50","message":"UNION SELECT password","action":"web","user":"hacker","attempts":1}'

# View stats
curl http://localhost:8000/api/stats | jq
```

**Dashboard auto-refresh setiap 5 detik!** 🎯

📖 **Dokumentasi lengkap**: Lihat [QUICK-START.md](QUICK-START.md)

---

## 🏗️ Architecture & Deployment

### **Demo Mode (Current Setup - Perfect for Portfolio)** ✨

```
┌────────────────────────────────────┐
│   Your Computer (localhost)        │
│                                    │
│  Backend API (8000) ←→ Frontend    │
│  • Manual test attacks             │
│  • ML detection demo               │
│  • No agents needed                │
└────────────────────────────────────┘
```

**Current Implementation:**
- Server runs on your local machine
- Send fake attacks via curl/Invoke-RestMethod
- ML engine detects patterns
- Dashboard shows results real-time

**Perfect for:**
- ✅ GitHub Portfolio showcase
- ✅ Job interviews demo
- ✅ Learning ML cybersecurity
- ✅ Testing detection algorithms

---

### **Production Mode (Optional - Real Monitoring)** 🏢

```
         ┌─────────────────────┐
         │  Central SOC Server │
         │  • Backend API      │
         │  • Dashboard        │
         │  • Database         │
         └──────────┬──────────┘
                    │ HTTPS
         ┌──────────┴──────────┐
         │                     │
    ┌────▼────┐           ┌────▼────┐
    │ Agent 1 │           │ Agent 2 │
    │ Windows │    ...    │  Linux  │
    │ (Real   │           │ (Real   │
    │ Monitor)│           │ Monitor)│
    └─────────┘           └─────────┘
```

**Production Deployment:**
1. Deploy backend to cloud (AWS, Railway, etc)
2. Install agents on endpoints to monitor:
   - **Windows**: `agents/windows/agent.py` (Event logs, processes, network)
   - **Linux**: `agents/linux/agent.py` (Auth logs, sudo, file integrity)
3. Configure agent `SERVER_URL` to central server
4. Agents auto-send security events 24/7
5. SOC team monitors all endpoints from dashboard

**Use Cases:**
- Company-wide security monitoring
- Detect insider threats
- Real-time incident response
- Compliance auditing

---

## 🧠 Machine Learning Detection
│   • Anomaly Detector (Isolation Forest)                 │
│   • Threat Classifier (Random Forest)                   │
└─────────────────────────────────────────────────────────┘
                     ▲
                     │
┌────────────────────┴────────────────────────────────────┐
│                                                          │
│   ┌──────────────────┐         ┌──────────────────┐   │
│   │  Windows Agent   │         │   Linux Agent    │   │
│   │  • Event Logs    │         │  • Auth Logs     │   │
│   │  • Processes     │         │  • File Integrity│   │
│   │  • Network       │         │  • Sudo Commands │   │
│   └──────────────────┘         └──────────────────┘   │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

---

## 📚 API Documentation

### Endpoints

#### **1. Health Check**
```http
GET /api/health
```

#### **2. Get All Threats**
```http
GET /api/threats?limit=100&severity=high
```

#### **3. Ingest Log Data**
```http
POST /api/logs/ingest
Content-Type: application/json

{
  "source_ip": "192.168.1.100",
  "destination_ip": "10.0.0.1",
  "port": 22,
  "protocol": "SSH",
  "action": "failed_auth",
  "user": "admin",
  "message": "Failed SSH login",
  "attempts": 5
}
```

#### **4. Get Statistics**
```http
GET /api/stats
```

#### **5. WebSocket (Real-time)**
```javascript
ws://localhost:8000/ws/threats
```

Full API documentation: **http://localhost:8000/api/docs**

---

## 🧪 Testing

### Automated Tests
```powershell
cd backend
pytest tests/
```

### Manual Testing

Lihat section **Usage → Test Threat Detection** di atas untuk command lengkap per OS.

**Quick Test:**

**Windows:**
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/logs/ingest" -Method Post -ContentType "application/json" -Body '{"source_ip":"10.0.0.1","message":"Failed password","action":"auth","user":"admin","attempts":10}'
```

**Linux/Mac:**
```bash
curl -X POST http://localhost:8000/api/logs/ingest -H "Content-Type: application/json" -d '{"source_ip":"10.0.0.1","message":"Failed password","action":"auth","user":"admin","attempts":10}'
```

Cek hasil di dashboard atau:
```powershell
# Windows
Invoke-RestMethod -Uri "http://localhost:8000/api/threats" -Method Get

# Linux/Mac
curl http://localhost:8000/api/threats | jq
```

---

## 🎓 Machine Learning Models

### Anomaly Detector
- **Algorithm**: Isolation Forest
- **Features**: Time-based, attempt count, port number, message patterns
- **Training**: Auto-trains on historical data
- **Accuracy**: ~90% anomaly detection rate

### Threat Classifier
- **Algorithm**: Random Forest + TF-IDF
- **Classes**: 9 threat types
- **Features**: Text-based (message content, patterns)
- **Accuracy**: ~85% classification accuracy

Train models:
```powershell
cd ml-models/train
python anomaly_detector.py
python threat_classifier.py
```

---

## 📁 Project Structure

```
sentinelai-threat-hunter/
├── backend/              # FastAPI + ML Engine
├── frontend/             # React Dashboard
├── ml-models/            # Training scripts
├── agents/               # Windows/Linux agents
├── docker/               # Docker configs
└── scripts/              # Setup utilities
```

---

## 🤝 Contributing

Contributions welcome! Fork → Branch → PR

---

## 📜 License

MIT License - see [LICENSE](LICENSE)

---

## 🎯 Roadmap

- [x] ML-powered threat detection
- [x] Real-time dashboard
- [x] MITRE ATT&CK mapping
- [x] Investigation modal
- [ ] Email/Slack alerts
- [ ] Threat intelligence APIs
- [ ] Auto-response playbooks
- [ ] Mobile app

---

**⭐ Star this repo if you find it useful!**

**Made with ❤️ for Blue Team defenders**
