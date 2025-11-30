# 🚀 SentinelAI Threat Hunter - Quick Start Guide

## 📋 System Requirements
- ✅ Python 3.8+ with virtual environment
- ✅ Node.js and npm
- ✅ Windows PowerShell

## 🎯 Quick Start (Super Easy!)

### Option 1: Automatic Launch (Recommended)
Just double-click or run:
```powershell
.\start-system.ps1
```

**What it does:**
- ✅ Automatically starts backend server (port 8000)
- ✅ Automatically starts frontend server (port 3000)
- ✅ Opens dashboard in browser
- ✅ Runs in separate windows (stable & persistent)

### Option 2: Stop System
```powershell
.\stop-system.ps1
```
Stops all backend and frontend processes safely.

### Option 3: Restart System
```powershell
.\restart-system.ps1
```
Stops and restarts everything automatically.

## 🌐 Access Points

### Main Dashboard
```
http://localhost:3000
```
Real-time threat monitoring dashboard with:
- Live threat detection
- Statistics & analytics
- MITRE ATT&CK mapping
- Investigation modal

### Backend API
```
http://localhost:8000
```

### API Documentation
```
http://localhost:8000/docs
```
Interactive Swagger UI for testing endpoints

## 🧪 Testing the System

### Test Attack Detection
Open a new PowerShell terminal and run:

```powershell
# Test Brute Force Attack
Invoke-RestMethod -Uri "http://localhost:8000/api/logs/ingest" -Method Post -ContentType "application/json" -Body '{"source_ip":"192.168.1.100","message":"Failed password for admin","action":"auth","user":"admin","attempts":20}'

# Test SQL Injection
Invoke-RestMethod -Uri "http://localhost:8000/api/logs/ingest" -Method Post -ContentType "application/json" -Body '{"source_ip":"10.0.0.50","message":"UNION SELECT password FROM users","action":"web","user":"hacker","attempts":1}'

# Test XSS Attack
Invoke-RestMethod -Uri "http://localhost:8000/api/logs/ingest" -Method Post -ContentType "application/json" -Body '{"source_ip":"172.16.0.25","message":"XSS payload with alert javascript","action":"web","user":"attacker","attempts":1}'

# Test Port Scanning
Invoke-RestMethod -Uri "http://localhost:8000/api/logs/ingest" -Method Post -ContentType "application/json" -Body '{"source_ip":"88.99.100.200","message":"nmap port scanning detected","action":"portscan","port":22,"user":"scanner","attempts":1}'

# Test Command Injection
Invoke-RestMethod -Uri "http://localhost:8000/api/logs/ingest" -Method Post -ContentType "application/json" -Body '{"source_ip":"45.67.89.123","message":"bash command injection detected","action":"command","user":"attacker","attempts":1}'
```

### Check Statistics
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/stats" -Method Get
```

### View All Threats
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/threats" -Method Get
```

## 🔧 Troubleshooting

### Frontend keeps disconnecting
**Solution:** Use the `start-system.ps1` script instead of manual npm commands. It runs in persistent windows.

### Port already in use
**Solution:** Run `.\stop-system.ps1` first, then `.\start-system.ps1`

### Backend not responding
**Solution:** Run `.\restart-system.ps1` to restart everything

### Environment variables not found
The scripts automatically refresh PATH variables. If issues persist:
1. Close all PowerShell windows
2. Reboot your machine
3. Run `.\start-system.ps1` again

## 📊 System Features

### ✅ Threat Detection
- Brute Force Attacks
- SQL Injection
- Cross-Site Scripting (XSS)
- Port Scanning
- Command Injection
- Privilege Escalation
- DDoS Attacks
- Malware Activity

### ✅ Dashboard Features
- Real-time statistics
- Threat severity classification
- MITRE ATT&CK framework mapping
- Detailed threat investigation modal
- Auto-refresh every 5 seconds
- Visual threat cards with recommendations

### ✅ API Endpoints
- `POST /api/logs/ingest` - Ingest security logs
- `GET /api/threats` - Get all detected threats
- `GET /api/stats` - Get system statistics
- `GET /api/threats/{id}` - Get specific threat details

## 💡 Pro Tips

1. **Keep windows open**: The backend and frontend windows must stay open for the system to work
2. **Use separate terminal for testing**: Open a third PowerShell window to send test attacks
3. **Check browser console**: Press F12 in browser to see any frontend errors
4. **Monitor backend logs**: Watch the backend window for API requests and threat detections
5. **Use restart script**: If anything goes wrong, just run `.\restart-system.ps1`

## 🎓 For GitHub Portfolio

This project demonstrates:
- ✅ AI/ML-powered threat detection
- ✅ Real-time security monitoring
- ✅ Full-stack development (FastAPI + React)
- ✅ Security frameworks (MITRE ATT&CK)
- ✅ Blue team defensive security
- ✅ Professional dashboard UI/UX
- ✅ RESTful API design
- ✅ Automated deployment scripts

Perfect for showcasing to recruiters and security teams! 🚀
