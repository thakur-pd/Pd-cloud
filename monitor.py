#!/usr/bin/env python3

"""
PD Cloud Personal - System Monitoring & Health Check Script
Monitors system resources and project status
"""

import psutil
import docker
import sqlite3
import json
from datetime import datetime
from pathlib import Path

class PDCloudMonitor:
    def __init__(self):
        self.docker_client = docker.from_env()
        self.db_path = "/data/pdcloud.db"
        
    def get_system_stats(self):
        """Get current system statistics"""
        cpu = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "cpu": {
                "percent": cpu,
                "count": psutil.cpu_count(),
                "freq": psutil.cpu_freq().current if psutil.cpu_freq() else 0
            },
            "memory": {
                "percent": memory.percent,
                "used_gb": memory.used / (1024**3),
                "total_gb": memory.total / (1024**3),
                "available_gb": memory.available / (1024**3)
            },
            "disk": {
                "percent": disk.percent,
                "used_gb": disk.used / (1024**3),
                "total_gb": disk.total / (1024**3),
                "free_gb": disk.free / (1024**3)
            }
        }
    
    def check_container_health(self):
        """Check Docker container health"""
        containers_status = []
        
        try:
            containers = self.docker_client.containers.list(all=True)
            
            for container in containers:
                containers_status.append({
                    "name": container.name,
                    "status": container.status,
                    "image": container.image.tags[0] if container.image.tags else "unknown",
                    "uptime": self._get_container_uptime(container),
                    "memory_mb": self._get_container_memory(container)
                })
        except Exception as e:
            print(f"Error checking containers: {e}")
        
        return containers_status
    
    def _get_container_uptime(self, container):
        """Get container uptime in seconds"""
        try:
            if container.status == "running":
                start_time = datetime.fromisoformat(
                    container.attrs['State']['StartedAt'].replace('Z', '+00:00')
                )
                uptime = (datetime.utcnow().replace(tzinfo=start_time.tzinfo) - start_time).total_seconds()
                return int(uptime)
        except:
            return 0
        return 0
    
    def _get_container_memory(self, container):
        """Get container memory usage in MB"""
        try:
            stats = container.stats(stream=False)
            memory = stats['memory_stats']['usage'] / (1024**2)
            return round(memory, 2)
        except:
            return 0
    
    def check_api_health(self):
        """Check API health"""
        try:
            import httpx
            response = httpx.get("http://localhost:8000/health", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def get_database_stats(self):
        """Get database statistics"""
        try:
            if not Path(self.db_path).exists():
                return None
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Count records
            cursor.execute("SELECT COUNT(*) FROM projects")
            projects = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM projects WHERE status='running'")
            running = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM backups")
            backups = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                "total_projects": projects,
                "running_projects": running,
                "total_backups": backups,
                "db_size_mb": Path(self.db_path).stat().st_size / (1024**2)
            }
        except Exception as e:
            print(f"Error getting database stats: {e}")
            return None
    
    def generate_report(self):
        """Generate comprehensive health report"""
        report = {
            "system": self.get_system_stats(),
            "containers": self.check_container_health(),
            "api": {
                "healthy": self.check_api_health()
            },
            "database": self.get_database_stats()
        }
        return report
    
    def print_report(self):
        """Print formatted health report"""
        report = self.generate_report()
        
        print("\n" + "="*60)
        print("PD CLOUD PERSONAL - HEALTH CHECK REPORT")
        print("="*60 + "\n")
        
        # System Stats
        print("📊 SYSTEM STATISTICS")
        print("-" * 60)
        sys_stats = report['system']
        print(f"  CPU Usage:      {sys_stats['cpu']['percent']}%")
        print(f"  Memory Usage:   {sys_stats['memory']['percent']}% ({sys_stats['memory']['used_gb']:.1f}GB / {sys_stats['memory']['total_gb']:.1f}GB)")
        print(f"  Disk Usage:     {sys_stats['disk']['percent']}% ({sys_stats['disk']['used_gb']:.1f}GB / {sys_stats['disk']['total_gb']:.1f}GB)")
        print()
        
        # Containers
        print("🐳 DOCKER CONTAINERS")
        print("-" * 60)
        for container in report['containers']:
            status_icon = "✓" if container['status'] == "running" else "✗"
            print(f"  {status_icon} {container['name']:20} | {container['status']:10} | Memory: {container['memory_mb']}MB")
        print()
        
        # API Health
        print("🔌 API STATUS")
        print("-" * 60)
        api_status = "✓ Healthy" if report['api']['healthy'] else "✗ Offline"
        print(f"  API Server:     {api_status}")
        print()
        
        # Database
        if report['database']:
            print("💾 DATABASE")
            print("-" * 60)
            db = report['database']
            print(f"  Total Projects: {db['total_projects']}")
            print(f"  Running:        {db['running_projects']}")
            print(f"  Backups:        {db['total_backups']}")
            print(f"  DB Size:        {db['db_size_mb']:.2f}MB")
        print()
        
        print("="*60)
        print(f"Report generated at: {sys_stats['timestamp']}")
        print("="*60 + "\n")
        
        return report

if __name__ == "__main__":
    monitor = PDCloudMonitor()
    monitor.print_report()
