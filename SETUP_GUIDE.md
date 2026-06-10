# PD Cloud Personal - Complete Setup Guide

## 📋 Table of Contents
1. [System Requirements](#system-requirements)
2. [Installation](#installation)
3. [First Time Setup](#first-time-setup)
4. [Usage Guide](#usage-guide)
5. [Project Management](#project-management)
6. [Advanced Configuration](#advanced-configuration)
7. [Troubleshooting](#troubleshooting)
8. [API Documentation](#api-documentation)

---

## System Requirements

### Minimum Requirements
- **OS**: Ubuntu 24.04 LTS
- **CPU**: 2 cores minimum
- **RAM**: 2GB minimum (4GB recommended)
- **Disk**: 10GB minimum (20GB recommended)
- **Network**: Stable internet connection

### Required Software
- Docker & Docker Compose
- Python 3.11+
- OpenSSL
- curl & wget

### Ports Required
- **Port 80** - HTTP traffic
- **Port 443** - HTTPS traffic  
- **Port 8000** - API backend (internal only)

---

## Installation

### Quick Install (Automatic)

```bash
# Step 1: Download installation script
curl -fsSL https://your-repo/install.sh -o install.sh

# Step 2: Run installer (requires root)
sudo bash install.sh

# Step 3: Follow on-screen instructions
```

### Manual Installation

#### Step 1: Update System
```bash
sudo apt-get update && sudo apt-get upgrade -y
```

#### Step 2: Install Docker
```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER
```

#### Step 3: Install Docker Compose
```bash
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

#### Step 4: Clone Repository
```bash
sudo mkdir -p /opt/pdcloud
cd /opt/pdcloud

# Copy all files to this directory:
# - main.py (Backend)
# - index.html (Dashboard)
# - login.html (Auth)
# - requirements.txt
# - docker-compose.yml
# - Dockerfile.backend
# - nginx.conf
# - .env (from .env.example)
```

#### Step 5: Generate SSL Certificates
```bash
sudo mkdir -p /opt/pdcloud/ssl
sudo openssl req -x509 -newkey rsa:4096 -keyout /opt/pdcloud/ssl/key.pem -out /opt/pdcloud/ssl/cert.pem -days 365 -nodes -subj "/C=IN/ST=Delhi/L=Delhi/O=PDCloud/CN=localhost"
```

#### Step 6: Create .env File
```bash
sudo cp .env.example /opt/pdcloud/.env

# Edit .env and change:
# - SECRET_KEY (generate: python3 -c 'import secrets; print(secrets.token_urlsafe(32))')
# - DATABASE_URL if using PostgreSQL
```

#### Step 7: Start Services
```bash
cd /opt/pdcloud
sudo docker-compose up -d

# Verify services are running
sudo docker-compose ps
```

---

## First Time Setup

### Access the Application

1. **Open Browser**
   ```
   https://localhost
   ```
   (Accept SSL warning - it's self-signed)

2. **Register Admin Account**
   - Click "Register" tab
   - Enter username
   - Enter email address
   - Create password (min 6 characters)
   - Click "Create Account"

3. **Login**
   - Use your registered credentials
   - You're now in the dashboard!

### Initial Configuration

1. **Change Admin Password** (Recommended)
   - Go to Settings → Change Password
   - Enter old and new password

2. **Setup SSL Certificate** (For production)
   - Generate Let's Encrypt certificate:
   ```bash
   sudo apt-get install certbot python3-certbot-nginx -y
   sudo certbot certonly --standalone -d yourdomain.com
   ```
   - Update `/opt/pdcloud/nginx.conf` with certificate paths
   - Restart Nginx:
   ```bash
   sudo docker-compose restart pdcloud-nginx
   ```

3. **Configure Domain** (Optional)
   - Edit `/opt/pdcloud/nginx.conf`
   - Replace `server_name _;` with `server_name yourdomain.com;`
   - Update DNS A record to point to your server IP
   - Restart services:
   ```bash
   sudo docker-compose restart pdcloud-nginx
   ```

---

## Usage Guide

### Dashboard

The dashboard shows real-time server statistics:
- **CPU Usage** - Percentage of CPU utilization
- **RAM Usage** - Memory usage percentage
- **Disk Usage** - Storage usage percentage
- **Running Projects** - Number of active projects

### Navigation

- **📊 Dashboard** - System overview and statistics
- **📦 Projects** - Manage all your applications
- **📁 File Manager** - Upload and manage files
- **🖥️ Terminal** - Web-based terminal access
- **🌐 Domains** - Manage domain names and SSL
- **🗄️ Databases** - Database management
- **💾 Backups** - Create and restore backups
- **📋 Logs** - System and application logs
- **⚙️ Settings** - Admin settings and configuration

---

## Project Management

### Creating a New Project

1. **Navigate to Projects** → Click "+ New Project"
2. **Fill in Details:**
   - **Project Name**: Unique name for your app
   - **Project Type**: Node.js, Python, PHP, or Static HTML
   - **Port**: Port number (e.g., 3000, 5000, 8080)
   - **Description**: Optional description

3. **Click Create** - Project will be created and stopped

### Project Status

- **Running** 🟢 - Project is active and accessible
- **Stopped** 🔴 - Project is not running
- **Error** 🟠 - Project has encountered an error

### Project Actions

| Action | Description |
|--------|-------------|
| **Start** | Start the project container |
| **Stop** | Stop the running project |
| **Restart** | Restart the project (stop and start) |
| **Delete** | Remove the project completely |
| **View Logs** | View project output/logs |
| **Edit** | Update project settings |

### Example Projects

#### Node.js Application
```bash
# Frontend will be at: http://localhost/projects/<project-id>
# API will be at: http://api.localhost/projects/<project-id>
```

#### Python Flask Application
```python
# app.py
from flask import Flask
app = Flask(__name__)

@app.route('/')
def hello():
    return 'Hello from PD Cloud!'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
```

#### Static HTML Website
```bash
# Simply upload your HTML files
# They will be served as-is
```

---

## Advanced Configuration

### Database Configuration

#### SQLite (Default)
- Automatically used
- Stored in `/opt/pdcloud/data/pdcloud.db`
- Good for small deployments

#### PostgreSQL (Production)

1. **Install PostgreSQL container:**
```yaml
# Add to docker-compose.yml
pdcloud-db:
  image: postgres:15
  environment:
    POSTGRES_PASSWORD: secure_password
    POSTGRES_DB: pdcloud
  volumes:
    - pdcloud-postgres:/var/lib/postgresql/data
```

2. **Update .env:**
```
DATABASE_URL=postgresql://postgres:secure_password@pdcloud-db:5432/pdcloud
```

3. **Restart:**
```bash
docker-compose down
docker-compose up -d
```

### Backup Configuration

#### Manual Backup
```bash
cd /opt/pdcloud
bash backup.sh
```

#### Automatic Backups (Already configured)
- Daily at 2:00 AM
- Stored in `/opt/pdcloud/backups/`
- Last 30 backups retained

#### Restore from Backup
```bash
# List backups
ls -la /opt/pdcloud/backups/

# Extract backup
cd /opt/pdcloud
tar -xzf backups/pdcloud_backup_YYYYMMDD_HHMMSS.tar.gz
```

### Monitoring Setup

#### View Real-time Logs
```bash
# All services
sudo docker-compose logs -f

# Specific service
sudo docker-compose logs -f pdcloud-api
sudo docker-compose logs -f pdcloud-nginx
```

#### CPU and Memory Monitoring
```bash
# Install monitoring tools
sudo apt-get install htop iotop -y

# Run htop
htop
```

### Performance Tuning

#### Increase Worker Processes
Edit `docker-compose.yml`:
```yaml
environment:
  - API_WORKERS=8  # Increase based on CPU cores
```

#### Optimize Nginx
Edit `nginx.conf`:
```nginx
worker_processes auto;  # Auto-detect CPU cores
worker_connections 2048;  # Increase if needed
```

---

## Troubleshooting

### Service Won't Start

**Problem:** Docker containers not running

**Solution:**
```bash
# Check service status
sudo docker-compose ps

# View logs
sudo docker-compose logs pdcloud-api

# Restart services
sudo docker-compose restart

# Full restart
sudo docker-compose down
sudo docker-compose up -d
```

### Database Issues

**Problem:** "Database connection error"

**Solution:**
```bash
# Reinitialize database
sudo docker-compose exec pdcloud-api python3 -c "
from main import Base, engine
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)
"

# Restart API
sudo docker-compose restart pdcloud-api
```

### High Memory Usage

**Problem:** Container using too much RAM

**Solution:**
```bash
# Limit memory in docker-compose.yml:
pdcloud-api:
  mem_limit: 1g
  memswap_limit: 1.5g
```

### Port Already in Use

**Problem:** Port 80 or 443 already in use

**Solution:**
```bash
# Find what's using the port
sudo lsof -i :80
sudo lsof -i :443

# Stop conflicting service
sudo systemctl stop <service_name>

# Or use different ports in docker-compose.yml
ports:
  - "8080:80"
  - "8443:443"
```

### SSL Certificate Issues

**Problem:** SSL certificate expired or invalid

**Solution:**
```bash
# Generate new self-signed certificate
sudo openssl req -x509 -newkey rsa:4096 -keyout /opt/pdcloud/ssl/key.pem -out /opt/pdcloud/ssl/cert.pem -days 365 -nodes

# Or use Let's Encrypt
sudo certbot renew --force-renewal
```

### Can't Access Dashboard

**Problem:** "Connection refused" or "Cannot reach server"

**Solution:**
1. Check if containers are running: `sudo docker-compose ps`
2. Check firewall: `sudo ufw status`
3. Allow ports: `sudo ufw allow 80,443/tcp`
4. Check logs: `sudo docker-compose logs`
5. Verify network: `sudo docker network ls`

---

## API Documentation

### Authentication

All API requests require a JWT token in the Authorization header:

```bash
curl -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  http://localhost:8000/api/projects
```

### Base URL
```
http://localhost:8000/api
```

### Authentication Endpoints

#### Register
```
POST /auth/register
Content-Type: application/json

{
  "username": "admin",
  "email": "admin@example.com",
  "password": "securepassword"
}

Response: { "access_token": "token", "token_type": "bearer" }
```

#### Login
```
POST /auth/login
Content-Type: application/json

{
  "username": "admin",
  "password": "securepassword"
}

Response: { "access_token": "token", "token_type": "bearer" }
```

### Project Endpoints

#### Get All Projects
```
GET /projects
```

#### Create Project
```
POST /projects
Content-Type: application/json

{
  "name": "My App",
  "project_type": "nodejs",
  "description": "My awesome app",
  "port": 3000
}
```

#### Get Project Details
```
GET /projects/{project_id}
```

#### Start Project
```
POST /projects/{project_id}/start
```

#### Stop Project
```
POST /projects/{project_id}/stop
```

#### Restart Project
```
POST /projects/{project_id}/restart
```

#### Delete Project
```
DELETE /projects/{project_id}
```

### Dashboard Endpoints

#### Get System Stats
```
GET /dashboard/stats

Response:
{
  "hostname": "server-name",
  "cpu_percent": 25.5,
  "ram_percent": 45.2,
  "disk_percent": 60.8,
  "disk_free_gb": 50.5,
  "uptime_seconds": 864000,
  "projects_running": 3,
  "total_projects": 5
}
```

### Domain Endpoints

#### Get All Domains
```
GET /domains
```

#### Create Domain
```
POST /domains
Content-Type: application/json

{
  "project_id": 1,
  "domain_name": "myapp.com",
  "subdomain": "api"
}
```

#### Delete Domain
```
DELETE /domains/{domain_id}
```

### Database Endpoints

#### Get All Databases
```
GET /databases
```

#### Create Database
```
POST /databases
Content-Type: application/json

{
  "project_id": 1,
  "db_name": "myapp_db",
  "db_type": "postgresql"
}
```

---

## Maintenance

### Regular Tasks

**Weekly:**
- Check disk space: `df -h`
- Review logs: `docker-compose logs`
- Verify all services running: `docker-compose ps`

**Monthly:**
- Update system: `sudo apt-get update && sudo apt-get upgrade -y`
- Update Docker images: `docker-compose pull`
- Test backup restore process

**Quarterly:**
- Security audit
- Performance review
- Update SSL certificates if needed

### Update PD Cloud

```bash
cd /opt/pdcloud

# Using update script
sudo bash update.sh

# Or manually
sudo docker-compose pull
sudo docker-compose down
sudo docker-compose up -d
```

### Uninstall

```bash
# Stop services
sudo systemctl stop pdcloud
sudo systemctl disable pdcloud

# Remove containers
cd /opt/pdcloud
sudo docker-compose down -v

# Remove installation
sudo rm -rf /opt/pdcloud

# Remove service file
sudo rm /etc/systemd/system/pdcloud.service
sudo systemctl daemon-reload
```

---

## Support & Resources

- **Dashboard URL**: https://localhost
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

---

## Security Best Practices

1. **Change Default Credentials**
   - Always create strong passwords
   - Update admin account after first login

2. **Use HTTPS**
   - Replace self-signed SSL with Let's Encrypt
   - Enable SSL/TLS for all connections

3. **Firewall Configuration**
   - Only open necessary ports
   - Use UFW or iptables

4. **Regular Backups**
   - Automated daily backups enabled
   - Test restore process regularly

5. **Keep Updated**
   - Update system packages regularly
   - Update Docker images

6. **Monitor Activity**
   - Review logs regularly
   - Set up alerts for errors

---

## Troubleshooting Quick Reference

| Issue | Quick Fix |
|-------|-----------|
| Services not starting | `sudo docker-compose restart` |
| Database errors | Reinitialize database |
| Can't access dashboard | Check firewall and port status |
| High memory usage | Increase swap or optimize apps |
| SSL certificate error | Regenerate or use Let's Encrypt |
| Projects not starting | Check logs: `docker-compose logs` |

---

## Version Information

- **Application**: PD Cloud Personal v1.0.0
- **Backend**: FastAPI 0.104.1
- **Frontend**: Modern HTML5 with CSS3 & Vanilla JS
- **Database**: SQLite (or PostgreSQL)
- **Reverse Proxy**: Nginx
- **Containerization**: Docker & Docker Compose

---

**Happy Cloud Managing! 🚀**

For more help, check logs: `sudo docker-compose logs -f`
