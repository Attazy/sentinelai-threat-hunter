"""
SentinelAI Linux Agent
Monitors Linux system for security events and sends to SentinelAI backend
"""

import os
import sys
import socket
import json
import requests
import time
import subprocess
from datetime import datetime
from collections import defaultdict
import re

class SentinelAILinuxAgent:
    def __init__(self, server_url="http://localhost:8000"):
        """
        Initialize Linux monitoring agent
        
        Args:
            server_url: SentinelAI backend API URL
        """
        self.server_url = server_url.rstrip('/')
        self.hostname = socket.gethostname()
        self.local_ip = self.get_local_ip()
        self.failed_attempts = defaultdict(int)
        self.auth_log = "/var/log/auth.log"  # Debian/Ubuntu
        
        # Try alternative auth log locations
        if not os.path.exists(self.auth_log):
            if os.path.exists("/var/log/secure"):
                self.auth_log = "/var/log/secure"  # RHEL/CentOS
        
        print(f"🛡️  SentinelAI Linux Agent Started")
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
    
    def tail_file(self, filepath):
        """Tail a log file (like tail -f)"""
        try:
            with open(filepath, 'r') as f:
                # Go to end of file
                f.seek(0, 2)
                
                while True:
                    line = f.readline()
                    if line:
                        yield line
                    else:
                        time.sleep(0.1)
        except FileNotFoundError:
            print(f"❌ Log file not found: {filepath}")
            print(f"💡 Try running with sudo or check log location")
            return
        except PermissionError:
            print(f"❌ Permission denied: {filepath}")
            print(f"💡 Run with sudo: sudo python3 agent.py")
            return
    
    def parse_auth_log(self, line):
        """Parse authentication log line"""
        # Failed SSH login
        if "Failed password" in line:
            match = re.search(r'Failed password for (\w+) from ([\d\.]+) port (\d+)', line)
            if match:
                user, ip, port = match.groups()
                self.failed_attempts[ip] += 1
                
                return {
                    "source_ip": ip,
                    "destination_ip": self.local_ip,
                    "port": int(port),
                    "protocol": "SSH",
                    "action": "failed_auth",
                    "user": user,
                    "message": f"Failed SSH login for {user} from {ip}",
                    "attempts": self.failed_attempts[ip],
                    "timestamp": datetime.now().isoformat()
                }
        
        # Invalid user
        elif "Invalid user" in line:
            match = re.search(r'Invalid user (\w+) from ([\d\.]+)', line)
            if match:
                user, ip = match.groups()
                self.failed_attempts[ip] += 1
                
                return {
                    "source_ip": ip,
                    "destination_ip": self.local_ip,
                    "port": 22,
                    "protocol": "SSH",
                    "action": "invalid_user",
                    "user": user,
                    "message": f"Invalid SSH user '{user}' from {ip}",
                    "attempts": self.failed_attempts[ip],
                    "timestamp": datetime.now().isoformat()
                }
        
        # Successful login
        elif "Accepted password" in line or "Accepted publickey" in line:
            match = re.search(r'Accepted \w+ for (\w+) from ([\d\.]+)', line)
            if match:
                user, ip = match.groups()
                
                # Only report privileged user logins
                if user in ['root', 'admin', 'ubuntu', 'ec2-user']:
                    return {
                        "source_ip": ip,
                        "destination_ip": self.local_ip,
                        "port": 22,
                        "protocol": "SSH",
                        "action": "successful_auth",
                        "user": user,
                        "message": f"Privileged user {user} logged in from {ip}",
                        "attempts": 1,
                        "timestamp": datetime.now().isoformat()
                    }
        
        # Sudo attempts
        elif "sudo:" in line and "COMMAND" in line:
            match = re.search(r'sudo:\s+(\w+).*COMMAND=(.*)', line)
            if match:
                user, command = match.groups()
                
                return {
                    "source_ip": self.local_ip,
                    "destination_ip": self.local_ip,
                    "action": "sudo_command",
                    "user": user,
                    "message": f"Sudo command executed by {user}: {command.strip()}",
                    "attempts": 1,
                    "timestamp": datetime.now().isoformat()
                }
        
        return None
    
    def monitor_auth_logs(self):
        """Monitor authentication logs"""
        print(f"👀 Monitoring authentication logs: {self.auth_log}")
        
        for line in self.tail_file(self.auth_log):
            log_data = self.parse_auth_log(line)
            
            if log_data:
                action = log_data['action']
                
                if action == 'failed_auth':
                    print(f"⚠️  Failed login: {log_data['user']} from {log_data['source_ip']} (attempts: {log_data['attempts']})")
                elif action == 'invalid_user':
                    print(f"⚠️  Invalid user: {log_data['user']} from {log_data['source_ip']}")
                elif action == 'successful_auth':
                    print(f"✅ Privileged login: {log_data['user']} from {log_data['source_ip']}")
                elif action == 'sudo_command':
                    print(f"🔐 Sudo: {log_data['user']} - {log_data['message'][:60]}")
                
                result = self.send_log(log_data)
                
                if result and result.get('status') == 'threat_detected':
                    threat = result['threat']
                    print(f"🚨 THREAT DETECTED: {threat['type']} (severity: {threat['severity']})")
    
    def monitor_network_connections(self):
        """Monitor network connections using netstat/ss"""
        print("🌐 Monitoring network connections...")
        
        seen_connections = set()
        
        while True:
            try:
                # Use ss command (modern alternative to netstat)
                result = subprocess.run(
                    ['ss', '-tn'],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                
                for line in result.stdout.split('\n'):
                    if 'ESTAB' in line:
                        parts = line.split()
                        if len(parts) >= 5:
                            remote_addr = parts[4]
                            if ':' in remote_addr:
                                remote_ip, remote_port = remote_addr.rsplit(':', 1)
                                
                                conn_key = (remote_ip, remote_port)
                                
                                if conn_key not in seen_connections:
                                    seen_connections.add(conn_key)
                                    
                                    log_data = {
                                        "source_ip": remote_ip,
                                        "destination_ip": self.local_ip,
                                        "port": int(remote_port) if remote_port.isdigit() else 0,
                                        "protocol": "TCP",
                                        "action": "connection_established",
                                        "message": f"New connection from {remote_ip}:{remote_port}",
                                        "attempts": 1,
                                        "timestamp": datetime.now().isoformat()
                                    }
                                    
                                    print(f"🔌 New connection: {remote_ip}:{remote_port}")
                                    self.send_log(log_data)
                
                time.sleep(10)
                
            except FileNotFoundError:
                print("⚠️  'ss' command not found, network monitoring disabled")
                return
            except Exception as e:
                print(f"Error monitoring connections: {e}")
                time.sleep(10)
    
    def monitor_file_changes(self, paths=['/etc/passwd', '/etc/shadow', '/etc/sudoers']):
        """Monitor critical file changes"""
        print(f"📁 Monitoring file changes: {', '.join(paths)}")
        
        file_mtimes = {}
        
        # Initialize modification times
        for path in paths:
            if os.path.exists(path):
                file_mtimes[path] = os.path.getmtime(path)
        
        while True:
            try:
                for path in paths:
                    if os.path.exists(path):
                        current_mtime = os.path.getmtime(path)
                        
                        if path in file_mtimes and current_mtime > file_mtimes[path]:
                            log_data = {
                                "source_ip": self.local_ip,
                                "destination_ip": self.local_ip,
                                "action": "file_modified",
                                "message": f"Critical file modified: {path}",
                                "attempts": 1,
                                "timestamp": datetime.now().isoformat()
                            }
                            
                            print(f"⚠️  File modified: {path}")
                            
                            result = self.send_log(log_data)
                            if result and result.get('status') == 'threat_detected':
                                print(f"🚨 THREAT DETECTED: {result['threat']['type']}")
                        
                        file_mtimes[path] = current_mtime
                
                time.sleep(5)
                
            except Exception as e:
                print(f"Error monitoring files: {e}")
                time.sleep(5)
    
    def run(self):
        """Start all monitoring threads"""
        import threading
        
        print("\n🚀 Starting SentinelAI Linux Agent...\n")
        
        # Check if running as root
        if os.geteuid() != 0:
            print("⚠️  Warning: Not running as root. Some features may be limited.")
            print("💡 For full functionality, run: sudo python3 agent.py\n")
        
        # Start monitoring threads
        threads = [
            threading.Thread(target=self.monitor_network_connections, daemon=True),
            threading.Thread(target=self.monitor_file_changes, daemon=True),
        ]
        
        for thread in threads:
            thread.start()
        
        # Run auth log monitoring in main thread
        try:
            self.monitor_auth_logs()
        except KeyboardInterrupt:
            print("\n\n👋 Agent stopped by user")
        except Exception as e:
            print(f"\n❌ Fatal error: {e}")


if __name__ == "__main__":
    # Configuration
    SERVER_URL = "http://localhost:8000"  # Change to your server URL
    
    # Create and run agent
    agent = SentinelAILinuxAgent(server_url=SERVER_URL)
    agent.run()
