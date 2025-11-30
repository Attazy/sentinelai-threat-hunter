# 🚀 Quick Start Guide - SentinelAI Threat Hunter

## Running the System

### Windows (PowerShell)

#### Start System
```powershell
cd sentinelai-threat-hunter
.\start-system.ps1
```

#### Stop System
```powershell
.\stop-system.ps1
```

#### Restart System
```powershell
.\restart-system.ps1
```

---

### Linux / Mac (Bash)

#### First Time Setup
```bash
# Make scripts executable
chmod +x start-system.sh stop-system.sh restart-system.sh
```

#### Start System
```bash
cd sentinelai-threat-hunter
./start-system.sh
```

#### Stop System
```bash
./stop-system.sh
```

#### Restart System
```bash
./restart-system.sh
```

---

## Access Points

Once the system is running:

- **🎯 Dashboard (Frontend):** http://localhost:3000
- **🔌 API Backend:** http://localhost:8000
- **📚 API Documentation:** http://localhost:8000/docs
- **❤️ Health Check:** http://localhost:8000/health

---

## Testing Threat Detection

### Send Attack Simulations

**Windows (PowerShell):**
```powershell
# Brute Force Attack
Invoke-RestMethod -Uri "http://localhost:8000/api/logs/ingest" -Method Post -ContentType "application/json" -Body '{"source_ip":"192.168.1.100","message":"Failed login attempt","action":"auth","user":"admin","attempts":15}'

# SQL Injection
Invoke-RestMethod -Uri "http://localhost:8000/api/logs/ingest" -Method Post -ContentType "application/json" -Body '{"source_ip":"10.0.0.50","message":"SELECT * FROM users UNION SELECT password","action":"web","user":"hacker","attempts":1}'

# XSS Attack
Invoke-RestMethod -Uri "http://localhost:8000/api/logs/ingest" -Method Post -ContentType "application/json" -Body '{"source_ip":"172.16.0.25","message":"XSS payload with alert script detected","action":"web","user":"attacker","attempts":1}'

# Port Scanning
Invoke-RestMethod -Uri "http://localhost:8000/api/logs/ingest" -Method Post -ContentType "application/json" -Body '{"source_ip":"88.99.100.200","message":"Port scan detected via nmap","action":"portscan","port":22,"user":"scanner","attempts":1}'
```

**Linux/Mac (Bash):**
```bash
# Brute Force Attack
curl -X POST http://localhost:8000/api/logs/ingest \
  -H "Content-Type: application/json" \
  -d '{"source_ip":"192.168.1.100","message":"Failed login attempt","action":"auth","user":"admin","attempts":15}'

# SQL Injection
curl -X POST http://localhost:8000/api/logs/ingest \
  -H "Content-Type: application/json" \
  -d '{"source_ip":"10.0.0.50","message":"SELECT * FROM users UNION SELECT password","action":"web","user":"hacker","attempts":1}'

# XSS Attack
curl -X POST http://localhost:8000/api/logs/ingest \
  -H "Content-Type: application/json" \
  -d '{"source_ip":"172.16.0.25","message":"XSS payload with alert script detected","action":"web","user":"attacker","attempts":1}'

# Port Scanning
curl -X POST http://localhost:8000/api/logs/ingest \
  -H "Content-Type: application/json" \
  -d '{"source_ip":"88.99.100.200","message":"Port scan detected via nmap","action":"portscan","port":22,"user":"scanner","attempts":1}'
```

---

## View Statistics

**Windows:**
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/stats" -Method Get
```

**Linux/Mac:**
```bash
curl http://localhost:8000/api/stats | jq
```

---

## Troubleshooting

### Port Already in Use

**Windows:**
```powershell
# Check what's using port 8000
netstat -ano | findstr :8000

# Kill process by PID
taskkill /PID <PID> /F
```

**Linux/Mac:**
```bash
# Check what's using port 8000
lsof -ti:8000

# Kill process
kill -9 $(lsof -ti:8000)
```

### Frontend Not Loading

1. Stop the system: `./stop-system.ps1` or `./stop-system.sh`
2. Clear port 3000 and 8000
3. Restart: `./restart-system.ps1` or `./restart-system.sh`

### Backend API Errors

Check backend logs in the terminal window or:
```bash
# Linux/Mac
tail -f /tmp/sentinelai-backend.log

# Windows - check the backend PowerShell window
```

---

## Features

- ✅ **Real-time Threat Detection** with ML-powered analysis
- ✅ **7 Attack Types** detected: Brute Force, SQL Injection, XSS, Port Scanning, Command Injection, DDoS, Malware
- ✅ **MITRE ATT&CK Framework** mapping
- ✅ **Live Dashboard** with auto-refresh every 5 seconds
- ✅ **Threat Investigation** modal with detailed analysis
- ✅ **Detection Rate Tracking** and severity classification
- ✅ **REST API** with interactive Swagger documentation

---

## Support

For issues or questions:
1. Check logs in terminal windows
2. Verify ports 8000 and 3000 are not in use
3. Ensure Python virtual environment is activated
4. Confirm Node.js is installed and in PATH

Happy Threat Hunting! 🎯🔍
