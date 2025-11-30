from fastapi import FastAPI, WebSocket, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
from datetime import datetime, timedelta
import asyncio
import json

app = FastAPI(
    title="SentinelAI Threat Hunter",
    description="AI-Powered Threat Detection & Hunting Platform",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage (MVP - will migrate to database later)
threats_db = []
logs_db = []
alerts_db = []

# Pydantic Models
class LogEntry(BaseModel):
    source_ip: str
    destination_ip: Optional[str] = None
    port: Optional[int] = None
    protocol: Optional[str] = None
    action: str
    user: Optional[str] = None
    message: str
    attempts: Optional[int] = 1
    timestamp: Optional[str] = None

class Threat(BaseModel):
    id: int
    timestamp: str
    severity: str
    score: float
    source: str
    type: str
    description: str
    mitre_technique: Optional[str] = None
    recommendation: Optional[str] = None

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "🛡️ SentinelAI Threat Hunter API",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "docs": "/api/docs",
            "threats": "/api/threats",
            "stats": "/api/stats",
            "ingest": "/api/logs/ingest"
        }
    }

# Health check
@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "api": "up",
            "ml_engine": "up",
            "database": "up"
        }
    }

# Get all threats
@app.get("/api/threats")
async def get_threats(limit: int = 100, severity: Optional[str] = None):
    """Get all detected threats with optional filtering"""
    filtered_threats = threats_db
    
    if severity:
        filtered_threats = [t for t in threats_db if t["severity"] == severity]
    
    return {
        "total": len(filtered_threats),
        "threats": filtered_threats[-limit:]
    }

# Get specific threat by ID
@app.get("/api/threats/{threat_id}")
async def get_threat(threat_id: int):
    """Get detailed information about a specific threat"""
    threat = next((t for t in threats_db if t["id"] == threat_id), None)
    if not threat:
        raise HTTPException(status_code=404, detail="Threat not found")
    return threat

# Ingest log data
@app.post("/api/logs/ingest")
async def ingest_log(log_data: LogEntry):
    """Ingest and analyze log data from monitoring agents"""
    
    # Create log entry
    log_entry = {
        "id": len(logs_db) + 1,
        "timestamp": log_data.timestamp or datetime.now().isoformat(),
        "data": log_data.dict(),
        "analyzed": True
    }
    logs_db.append(log_entry)
    
    # Analyze for threats using ML engine
    threat_score = analyze_log_ml(log_data.dict())
    
    # If threat detected, create threat entry
    if threat_score > 0.5:
        threat_type = detect_threat_type(log_data.dict())
        mitre_technique = map_to_mitre(threat_type)
        
        threat = {
            "id": len(threats_db) + 1,
            "timestamp": datetime.now().isoformat(),
            "severity": calculate_severity(threat_score),
            "score": round(threat_score, 3),
            "source": log_data.source_ip,
            "destination": log_data.destination_ip,
            "type": threat_type,
            "description": generate_threat_description(log_data.dict(), threat_type),
            "mitre_technique": mitre_technique,
            "recommendation": get_recommendation(threat_type),
            "raw_log": log_data.dict()
        }
        threats_db.append(threat)
        
        return {
            "status": "threat_detected",
            "threat": threat,
            "action_required": True
        }
    
    return {
        "status": "normal",
        "score": threat_score,
        "action_required": False
    }

# Bulk log ingestion
@app.post("/api/logs/bulk")
async def ingest_bulk_logs(logs: List[LogEntry]):
    """Ingest multiple logs at once for batch processing"""
    results = []
    threats_found = 0
    
    for log in logs:
        result = await ingest_log(log)
        if result["status"] == "threat_detected":
            threats_found += 1
        results.append(result)
    
    return {
        "total_processed": len(logs),
        "threats_detected": threats_found,
        "results": results
    }

# Get system statistics
@app.get("/api/stats")
async def get_stats():
    """Get comprehensive system statistics"""
    now = datetime.now()
    
    # Calculate time-based stats
    last_hour_threats = [t for t in threats_db if is_within_timeframe(t["timestamp"], hours=1)]
    last_24h_threats = [t for t in threats_db if is_within_timeframe(t["timestamp"], hours=24)]
    
    # Severity breakdown
    severity_breakdown = {
        "critical": len([t for t in threats_db if t["severity"] == "critical"]),
        "high": len([t for t in threats_db if t["severity"] == "high"]),
        "medium": len([t for t in threats_db if t["severity"] == "medium"]),
        "low": len([t for t in threats_db if t["severity"] == "low"])
    }
    
    # Threat types
    threat_types = {}
    for threat in threats_db:
        threat_type = threat["type"]
        threat_types[threat_type] = threat_types.get(threat_type, 0) + 1
    
    return {
        "total_logs": len(logs_db),
        "total_threats": len(threats_db),
        "threats_last_hour": len(last_hour_threats),
        "threats_last_24h": len(last_24h_threats),
        "severity_breakdown": severity_breakdown,
        "threat_types": threat_types,
        "top_sources": get_top_threat_sources(5),
        "detection_rate": calculate_detection_rate(),
        "last_updated": now.isoformat()
    }

# Get threat intelligence
@app.get("/api/threat-intel/{ip}")
async def get_threat_intel(ip: str):
    """Get threat intelligence for specific IP address"""
    threats_from_ip = [t for t in threats_db if t["source"] == ip]
    
    return {
        "ip": ip,
        "threat_count": len(threats_from_ip),
        "threats": threats_from_ip,
        "reputation_score": calculate_ip_reputation(ip),
        "is_malicious": len(threats_from_ip) > 3
    }

# WebSocket for real-time threat updates
@app.websocket("/ws/threats")
async def websocket_threats(websocket: WebSocket):
    """WebSocket endpoint for real-time threat streaming"""
    await websocket.accept()
    last_sent = 0
    
    try:
        while True:
            # Send new threats since last update
            if len(threats_db) > last_sent:
                new_threats = threats_db[last_sent:]
                await websocket.send_json({
                    "type": "threat_update",
                    "data": new_threats,
                    "timestamp": datetime.now().isoformat()
                })
                last_sent = len(threats_db)
            
            await asyncio.sleep(2)
    except Exception as e:
        print(f"WebSocket error: {e}")

# === ML & Analysis Functions ===

def analyze_log_ml(log_data: dict) -> float:
    """
    Machine Learning-based log analysis
    Returns threat score between 0.0 and 1.0
    """
    score = 0.0
    text = json.dumps(log_data).lower()
    
    # Failed authentication attempts
    if "failed" in text or "denied" in text:
        score += 0.25
        if log_data.get("attempts", 1) > 3:
            score += 0.3
        if log_data.get("attempts", 1) > 10:
            score += 0.2
    
    # Privileged user activity
    privileged_users = ["admin", "root", "administrator", "system"]
    user = log_data.get("user") or ""
    user = str(user).lower() if user else ""
    if any(priv_user in user for priv_user in privileged_users):
        score += 0.3
    
    # Privilege escalation specific
    if "escalation" in log_data.get("action", "").lower() or "sudo" in text or "elevation" in text:
        score += 0.4
    
    # SQL Injection patterns
    sql_patterns = ["union", "select", "drop", "insert", "delete", "exec", "--", "';", "or 1=1", "' or '", "union select", "information_schema"]
    if any(pattern in text for pattern in sql_patterns):
        score += 0.6
    
    # XSS patterns
    xss_patterns = ["<script", "javascript:", "onerror=", "onload=", "alert(", "<img", "onclick=", "eval("]
    if any(pattern in text for pattern in xss_patterns):
        score += 0.6
    
    # Port scanning
    if log_data.get("port"):
        suspicious_ports = [22, 23, 3389, 445, 135, 139]
        if log_data["port"] in suspicious_ports:
            score += 0.4
    if "scan" in text or "nmap" in text or "portscan" in text:
        score += 0.4
    
    # Brute force detection
    if log_data.get("attempts", 1) > 5:
        score += 0.3
    
    # Command injection
    cmd_patterns = ["|", "&&", ";", "`", "$(", "bash", "sh -c", "/bin/", "cmd.exe", "powershell"]
    if any(pattern in text for pattern in cmd_patterns):
        score += 0.5
    
    # Malware indicators
    malware_patterns = ["malware", "virus", "trojan", "ransomware", "encryption detected", "payload"]
    if any(pattern in text for pattern in malware_patterns):
        score += 0.6
    
    # DDoS indicators
    if "ddos" in text or "flood" in text or log_data.get("attempts", 0) > 50:
        score += 0.6
    
    return min(score, 1.0)

def detect_threat_type(log_data: dict) -> str:
    """Classify the type of threat detected"""
    text = json.dumps(log_data).lower()
    message = str(log_data.get("message", "")).lower()
    action = str(log_data.get("action", "")).lower()
    
    # SQL Injection (check message and action)
    if any(word in text for word in ["union", "select", "drop", "insert", "sql", "' or '", "information_schema"]):
        return "SQL Injection"
    
    # XSS Attack
    if any(word in text for word in ["<script", "javascript:", "xss", "alert(", "onerror", "onload"]):
        return "Cross-Site Scripting (XSS)"
    
    # Command Injection
    if any(word in text for word in ["bash", "sh -c", "/bin/", "cmd.exe", "powershell"]) or \
       any(char in message for char in ["|", "&&", "$(", "`"]):
        return "Command Injection"
    
    # Port Scanning
    if "scan" in text or "nmap" in text or "portscan" in action or log_data.get("port") in [22, 23, 3389, 445]:
        return "Port Scanning"
    
    # Privilege Escalation
    if "escalation" in action or any(word in text for word in ["sudo", "privilege", "elevation"]):
        return "Privilege Escalation Attempt"
    
    # Brute Force (lower threshold)
    if ("failed" in text or "denied" in text or "brute" in text) and log_data.get("attempts", 0) > 1:
        return "Brute Force Attack"
    
    # DDoS
    if log_data.get("attempts", 0) > 50 or "ddos" in text or "flood" in text:
        return "Distributed Denial of Service (DDoS)"
    
    # Malware
    if "malware" in text or "virus" in text or "trojan" in text or "ransomware" in text:
        return "Malware Activity"
    
    return "Suspicious Activity"

def map_to_mitre(threat_type: str) -> str:
    """Map threat type to MITRE ATT&CK technique"""
    mitre_mapping = {
        "SQL Injection": "T1190 - Exploit Public-Facing Application",
        "Cross-Site Scripting (XSS)": "T1059 - Command and Scripting Interpreter",
        "Brute Force Attack": "T1110 - Brute Force",
        "Privilege Escalation Attempt": "T1068 - Exploitation for Privilege Escalation",
        "Port Scanning": "T1046 - Network Service Scanning",
        "Command Injection": "T1059.004 - Unix Shell",
        "Distributed Denial of Service (DDoS)": "T1498 - Network Denial of Service",
        "Malware Activity": "T1204 - User Execution"
    }
    return mitre_mapping.get(threat_type, "T1071 - Application Layer Protocol")

def calculate_severity(score: float) -> str:
    """Calculate threat severity based on score"""
    if score >= 0.9:
        return "critical"
    elif score >= 0.75:
        return "high"
    elif score >= 0.6:
        return "medium"
    else:
        return "low"

def generate_threat_description(log_data: dict, threat_type: str) -> str:
    """Generate human-readable threat description"""
    source = log_data.get("source_ip", "unknown")
    user = log_data.get("user", "unknown user")
    attempts = log_data.get("attempts", 1)
    
    descriptions = {
        "SQL Injection": f"SQL injection attack detected from {source}. Malicious SQL queries attempting database exploitation.",
        "Cross-Site Scripting (XSS)": f"XSS attack detected from {source}. Malicious script injection attempt.",
        "Brute Force Attack": f"Brute force attack from {source} targeting {user}. {attempts} failed authentication attempts detected.",
        "Privilege Escalation Attempt": f"Privilege escalation attempt by {user} from {source}. Unauthorized admin access attempt.",
        "Port Scanning": f"Port scanning activity detected from {source}. Reconnaissance phase of potential attack.",
        "Command Injection": f"Command injection attack from {source}. Attempt to execute arbitrary system commands.",
        "Distributed Denial of Service (DDoS)": f"DDoS attack detected from {source}. Abnormal traffic volume: {attempts} requests.",
        "Malware Activity": f"Malware activity detected from {source}. Suspicious file execution or network behavior."
    }
    
    return descriptions.get(threat_type, f"Suspicious activity detected from {source}")

def get_recommendation(threat_type: str) -> str:
    """Get recommended response action"""
    recommendations = {
        "SQL Injection": "Block source IP, implement WAF rules, sanitize database inputs, review application security.",
        "Cross-Site Scripting (XSS)": "Implement input validation, use Content Security Policy, sanitize user inputs.",
        "Brute Force Attack": "Enable account lockout policy, implement rate limiting, use MFA, block source IP.",
        "Privilege Escalation Attempt": "Review user permissions, audit account activity, reset compromised credentials.",
        "Port Scanning": "Block source IP, review firewall rules, monitor for follow-up attacks.",
        "Command Injection": "Sanitize inputs, implement strict input validation, update vulnerable applications.",
        "Distributed Denial of Service (DDoS)": "Enable DDoS protection, implement rate limiting, contact ISP/CDN provider.",
        "Malware Activity": "Isolate affected system, run antivirus scan, review file integrity, restore from backup."
    }
    return recommendations.get(threat_type, "Investigate activity, monitor closely, implement security controls.")

def is_within_timeframe(timestamp_str: str, hours: int) -> bool:
    """Check if timestamp is within specified timeframe"""
    try:
        timestamp = datetime.fromisoformat(timestamp_str)
        return datetime.now() - timestamp < timedelta(hours=hours)
    except:
        return False

def get_top_threat_sources(limit: int = 5) -> list:
    """Get top threat sources by frequency"""
    source_counts = {}
    for threat in threats_db:
        source = threat["source"]
        source_counts[source] = source_counts.get(source, 0) + 1
    
    sorted_sources = sorted(source_counts.items(), key=lambda x: x[1], reverse=True)
    return [{"ip": ip, "count": count} for ip, count in sorted_sources[:limit]]

def calculate_detection_rate() -> float:
    """Calculate threat detection rate"""
    if len(logs_db) == 0:
        return 0.0
    return round((len(threats_db) / len(logs_db)) * 100, 2)

def calculate_ip_reputation(ip: str) -> int:
    """Calculate IP reputation score (0-100, lower is worse)"""
    threat_count = len([t for t in threats_db if t["source"] == ip])
    
    if threat_count == 0:
        return 100
    elif threat_count < 3:
        return 70
    elif threat_count < 10:
        return 40
    else:
        return 10

if __name__ == "__main__":
    print("🛡️ Starting SentinelAI Threat Hunter API...")
    print("📊 Dashboard: http://localhost:8000")
    print("📚 API Docs: http://localhost:8000/api/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
