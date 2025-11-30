"""
SentinelAI Windows Agent
Monitors Windows system for security events and sends to SentinelAI backend
"""

import psutil
import socket
import json
import requests
import time
import win32evtlog
import win32evtlogutil
import win32security
import win32con
from datetime import datetime
from collections import defaultdict

class SentinelAIWindowsAgent:
    def __init__(self, server_url="http://localhost:8000"):
        """
        Initialize Windows monitoring agent
        
        Args:
            server_url: SentinelAI backend API URL
        """
        self.server_url = server_url.rstrip('/')
        self.hostname = socket.gethostname()
        self.local_ip = self.get_local_ip()
        self.failed_attempts = defaultdict(int)
        
        print(f"🛡️  SentinelAI Windows Agent Started")
        print(f"📡 Server: {self.server_url}")
        print(f"🖥️  Hostname: {self.hostname}")
        print(f"🌐 Local IP: {self.local_ip}")
    
    def get_local_ip(self):
        """Get local IP address"""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "127.0.0.1"
    
    def send_log(self, log_data):
        """Send log data to SentinelAI backend"""
        try:
            response = requests.post(
                f"{self.server_url}/api/logs/ingest",
                json=log_data,
                timeout=5
            )
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"❌ Error sending log: {e}")
            return None
    
    def monitor_security_events(self):
        """Monitor Windows Security Event Log"""
        print("👀 Monitoring Windows Security Events...")
        
        try:
            server = 'localhost'
            logtype = 'Security'
            hand = win32evtlog.OpenEventLog(server, logtype)
            flags = win32evtlog.EVENTLOG_BACKWARDS_READ | win32evtlog.EVENTLOG_SEQUENTIAL_READ
            
            total = win32evtlog.GetNumberOfEventLogRecords(hand)
            
            while True:
                events = win32evtlog.ReadEventLog(hand, flags, 0)
                
                for event in events:
                    event_id = event.EventID & 0xFFFF
                    
                    # Event ID 4625: Failed logon
                    if event_id == 4625:
                        self.handle_failed_logon(event)
                    
                    # Event ID 4624: Successful logon
                    elif event_id == 4624:
                        self.handle_successful_logon(event)
                    
                    # Event ID 4720: User account created
                    elif event_id == 4720:
                        self.handle_account_created(event)
                    
                    # Event ID 4732: Member added to security-enabled local group
                    elif event_id == 4732:
                        self.handle_group_membership_change(event)
                
                time.sleep(5)  # Check every 5 seconds
                
        except Exception as e:
            print(f"❌ Error monitoring events: {e}")
            print("⚠️  Note: Run as Administrator to monitor Security logs")
    
    def handle_failed_logon(self, event):
        """Handle failed logon attempt"""
        try:
            # Extract source IP/hostname
            source_ip = "unknown"
            user = "unknown"
            
            # Parse event data
            if event.StringInserts:
                if len(event.StringInserts) > 5:
                    user = event.StringInserts[5]
                if len(event.StringInserts) > 18:
                    source_ip = event.StringInserts[18]
            
            # Track failed attempts
            self.failed_attempts[source_ip] += 1
            
            log_data = {
                "source_ip": source_ip,
                "destination_ip": self.local_ip,
                "port": 3389,  # RDP port
                "protocol": "RDP/SMB",
                "action": "failed_logon",
                "user": user,
                "message": f"Failed logon attempt for user {user} from {source_ip}",
                "attempts": self.failed_attempts[source_ip],
                "timestamp": datetime.now().isoformat()
            }
            
            print(f"⚠️  Failed logon: {user} from {source_ip} (attempts: {self.failed_attempts[source_ip]})")
            
            result = self.send_log(log_data)
            if result and result.get('status') == 'threat_detected':
                print(f"🚨 THREAT DETECTED: {result['threat']['type']}")
        
        except Exception as e:
            print(f"Error processing failed logon: {e}")
    
    def handle_successful_logon(self, event):
        """Handle successful logon"""
        try:
            user = "unknown"
            if event.StringInserts and len(event.StringInserts) > 5:
                user = event.StringInserts[5]
            
            # Only log admin/privileged logons
            if user.lower() in ['administrator', 'admin', 'system']:
                log_data = {
                    "source_ip": self.local_ip,
                    "destination_ip": self.local_ip,
                    "action": "successful_logon",
                    "user": user,
                    "message": f"Privileged user {user} logged on successfully",
                    "attempts": 1,
                    "timestamp": datetime.now().isoformat()
                }
                
                print(f"✅ Privileged logon: {user}")
                self.send_log(log_data)
        
        except Exception as e:
            print(f"Error processing successful logon: {e}")
    
    def handle_account_created(self, event):
        """Handle new user account creation"""
        try:
            user = "unknown"
            if event.StringInserts and len(event.StringInserts) > 0:
                user = event.StringInserts[0]
            
            log_data = {
                "source_ip": self.local_ip,
                "destination_ip": self.local_ip,
                "action": "account_created",
                "user": user,
                "message": f"New user account created: {user}",
                "attempts": 1,
                "timestamp": datetime.now().isoformat()
            }
            
            print(f"👤 New account created: {user}")
            
            result = self.send_log(log_data)
            if result and result.get('status') == 'threat_detected':
                print(f"🚨 THREAT DETECTED: {result['threat']['type']}")
        
        except Exception as e:
            print(f"Error processing account creation: {e}")
    
    def handle_group_membership_change(self, event):
        """Handle group membership changes"""
        try:
            user = "unknown"
            group = "unknown"
            
            if event.StringInserts:
                if len(event.StringInserts) > 0:
                    user = event.StringInserts[0]
                if len(event.StringInserts) > 2:
                    group = event.StringInserts[2]
            
            log_data = {
                "source_ip": self.local_ip,
                "destination_ip": self.local_ip,
                "action": "group_membership_change",
                "user": user,
                "message": f"User {user} added to group {group}",
                "attempts": 1,
                "timestamp": datetime.now().isoformat()
            }
            
            print(f"👥 Group membership changed: {user} → {group}")
            
            result = self.send_log(log_data)
            if result and result.get('status') == 'threat_detected':
                print(f"🚨 THREAT DETECTED: {result['threat']['type']}")
        
        except Exception as e:
            print(f"Error processing group change: {e}")
    
    def monitor_network_connections(self):
        """Monitor active network connections"""
        print("🌐 Monitoring network connections...")
        
        seen_connections = set()
        
        while True:
            try:
                connections = psutil.net_connections(kind='inet')
                
                for conn in connections:
                    if conn.status == 'ESTABLISHED' and conn.raddr:
                        conn_key = (conn.raddr.ip, conn.raddr.port, conn.laddr.port)
                        
                        if conn_key not in seen_connections:
                            seen_connections.add(conn_key)
                            
                            log_data = {
                                "source_ip": conn.raddr.ip,
                                "destination_ip": self.local_ip,
                                "port": conn.raddr.port,
                                "protocol": "TCP",
                                "action": "connection_established",
                                "message": f"New connection from {conn.raddr.ip}:{conn.raddr.port} to local port {conn.laddr.port}",
                                "attempts": 1,
                                "timestamp": datetime.now().isoformat()
                            }
                            
                            print(f"🔌 New connection: {conn.raddr.ip}:{conn.raddr.port} → :{conn.laddr.port}")
                            self.send_log(log_data)
                
                time.sleep(10)  # Check every 10 seconds
                
            except Exception as e:
                print(f"Error monitoring connections: {e}")
                time.sleep(10)
    
    def monitor_process_creations(self):
        """Monitor new process creations"""
        print("⚙️  Monitoring process creations...")
        
        known_processes = {p.pid for p in psutil.process_iter()}
        
        while True:
            try:
                current_processes = set()
                
                for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                    current_processes.add(proc.pid)
                    
                    # Check for new processes
                    if proc.pid not in known_processes:
                        try:
                            cmdline = ' '.join(proc.cmdline()) if proc.cmdline() else proc.name()
                            
                            # Look for suspicious processes
                            suspicious_keywords = ['powershell', 'cmd', 'nc.exe', 'netcat', 'psexec']
                            is_suspicious = any(keyword in cmdline.lower() for keyword in suspicious_keywords)
                            
                            if is_suspicious:
                                log_data = {
                                    "source_ip": self.local_ip,
                                    "destination_ip": self.local_ip,
                                    "action": "suspicious_process",
                                    "message": f"Suspicious process started: {cmdline}",
                                    "attempts": 1,
                                    "timestamp": datetime.now().isoformat()
                                }
                                
                                print(f"⚠️  Suspicious process: {proc.name()} - {cmdline}")
                                
                                result = self.send_log(log_data)
                                if result and result.get('status') == 'threat_detected':
                                    print(f"🚨 THREAT DETECTED: {result['threat']['type']}")
                        
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            pass
                
                known_processes = current_processes
                time.sleep(5)
                
            except Exception as e:
                print(f"Error monitoring processes: {e}")
                time.sleep(5)
    
    def run(self):
        """Start all monitoring threads"""
        import threading
        
        print("\n🚀 Starting SentinelAI Windows Agent...\n")
        
        # Start monitoring threads
        threads = [
            threading.Thread(target=self.monitor_network_connections, daemon=True),
            threading.Thread(target=self.monitor_process_creations, daemon=True),
        ]
        
        for thread in threads:
            thread.start()
        
        # Run security event monitoring in main thread
        try:
            self.monitor_security_events()
        except KeyboardInterrupt:
            print("\n\n👋 Agent stopped by user")
        except Exception as e:
            print(f"\n❌ Fatal error: {e}")


if __name__ == "__main__":
    # Configuration
    SERVER_URL = "http://localhost:8000"  # Change to your server URL
    
    # Create and run agent
    agent = SentinelAIWindowsAgent(server_url=SERVER_URL)
    agent.run()
