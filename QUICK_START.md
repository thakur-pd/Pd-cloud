# 🚀 PD Cloud Personal - Quick Start Guide

## ⚡ 5-Minute Setup

### What You Need
- Ubuntu 24.04 LTS server
- Root access (sudo)
- 2GB RAM, 10GB disk space

### Installation (Copy & Paste)

```bash
# 1. Update system
sudo apt-get update && sudo apt-get upgrade -y

# 2. Download and run installer
curl -fsSL https://raw.githubusercontent.com/your-username/pdcloud/main/install.sh | sudo bash

# 3. Wait for installation to complete (5-10 minutes)
# 4. Open browser: https://localhost
# 5. Register admin account
# 6. Done! Start creating projects
```

---

## 📋 Manual Installation (If auto-install fails)

### Step 1: Install Docker
```bash
sudo apt-get install -y docker.io docker-compose
sudo usermod -aG docker $USER
```

### Step 2: Setup Directory
```bash
sudo mkdir -p /opt/pdcloud && cd /opt/pdcloud
```

### Step 3: Copy Files
Download and copy these files to `/opt/pdcloud/`:
- `main.py`
- `index.html`
- `login.html`
- `requirements.txt`
- `docker-compose.yml`
- `Dockerfile.backend`
- `nginx.conf`
- `.env.example`

### Step 4: Create Configuration
```bash
sudo cp .env.example .env
# Generate SECRET_KEY
SECRET=$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')
echo "SECRET_KEY=$SECRET" >> .env
```

### Step 5: Generate SSL
```bash
sudo mkdir -p ssl
sudo openssl req -x509 -newkey rsa:4096 -keyout ssl/key.pem -out ssl/cert.pem -days 365 -nodes -subj "/C=IN/ST=Delhi/L=Delhi/O=PDCloud/CN=localhost"
```

### Step 6: Start Services
```bash
sudo docker-compose up -d
sleep 10
sudo docker-compose logs pdcloud-api
```

### Step 7: Access Dashboard
```
https://localhost
```
(Accept SSL warning - it's self-signed)

---

## 🎯 First Login

1. **Register Admin**
   - Click "Register" tab
   - Username: `admin` (or preferred)
   - Email: `your-email@example.com`
   - Password: Strong password
   - Click "Create Account"

2. **You're In!**
   - See system dashboard
   - Navigate using sidebar menu
   - Start creating projects

---

## 📊 Dashboard Menu

```
📊 Dashboard     → System stats (CPU, RAM, Disk)
📦 Projects      → Create and manage apps
📁 File Manager  → Upload files
🖥️ Terminal      → Web-based terminal
🌐 Domains       → Custom domain mapping
🗄️ Databases     → Database management
💾 Backups       → Backup & restore
📋 Logs          → System logs
⚙️ Settings      → Admin settings
```

---

## 🎮 Create Your First Project

1. **Go to Projects** → Click "+ New Project"
2. **Fill in:**
   - **Name**: My First App
   - **Type**: Node.js (or Python/PHP/Static)
   - **Port**: 3000
3. **Click Create** → Project created!
4. **Click Start** → Project running!

---

## 📚 Next Steps

### Learn More
- Read: `README.md`
- Full Guide: `SETUP_GUIDE.md`
- Deploy Checklist: `DEPLOYMENT_CHECKLIST.md`

### Configure Production
1. Get domain name
2. Update DNS
3. Install Let's Encrypt SSL
4. Update nginx.conf
5. Restart services

### Setup SSL (Let's Encrypt)
```bash
sudo apt-get install certbot -y
sudo certbot certonly --standalone -d yourdomain.com

# Update nginx.conf and restart
```

---

## 🔧 Useful Commands

```bash
# View logs
sudo docker-compose logs -f

# Restart services
sudo docker-compose restart

# Check status
sudo docker-compose ps

# Stop services
sudo docker-compose down

# Create backup
cd /opt/pdcloud && bash backup.sh

# Monitor health
python3 /opt/pdcloud/monitor.py
```

---

## ✅ Verify Installation

```bash
# Check API
curl -k https://localhost/health

# Check if containers running
sudo docker-compose ps

# View dashboard
# Open: https://localhost
```

---

## ⚠️ Troubleshooting

### Can't access dashboard
```bash
# Check if services running
sudo docker-compose ps

# If not running, start them
sudo docker-compose up -d

# Check logs
sudo docker-compose logs pdcloud-api
```

### Port already in use
```bash
# Find what's using port 80/443
sudo lsof -i :80
sudo lsof -i :443

# Kill the process or stop the service
```

### Database error
```bash
# Reinitialize database
sudo docker-compose exec pdcloud-api python3 -c "
from main import Base, engine
Base.metadata.create_all(bind=engine)
"
```

---

## 📞 Getting Help

1. **Check Logs**: `docker-compose logs -f`
2. **Read Guide**: `SETUP_GUIDE.md`
3. **API Docs**: http://localhost:8000/docs
4. **Health Check**: http://localhost:8000/health

---

## 🎉 You're All Set!

Your personal control panel is ready to use. No more terminal after this!

**Happy hosting! 🚀**

---

## 📁 All Files Provided

✓ `main.py` - Backend API
✓ `index.html` - Dashboard  
✓ `login.html` - Login page
✓ `docker-compose.yml` - Docker config
✓ `Dockerfile.backend` - Backend image
✓ `nginx.conf` - Web server
✓ `requirements.txt` - Dependencies
✓ `.env.example` - Config template
✓ `install.sh` - Auto installer
✓ `monitor.py` - Health monitoring
✓ `README.md` - Overview
✓ `SETUP_GUIDE.md` - Full guide
✓ `DEPLOYMENT_CHECKLIST.md` - Step-by-step
✓ `PROJECT_SUMMARY.md` - Technical details
✓ `QUICK_START.md` - This file

---

## 🚀 One-Command Install

```bash
# Just run this:
curl -fsSL https://your-repo/install.sh | sudo bash
```

---

**That's it! Enjoy your self-hosted control panel!**
