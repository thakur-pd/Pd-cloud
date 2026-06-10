# PD Cloud Personal 🚀

A complete self-hosted control panel for managing web applications, projects, and servers on Ubuntu 24.04 LTS. No terminal needed after setup!

## ✨ Features

### Core Features
- ✅ **Single Admin Dashboard** - One unified interface for everything
- ✅ **Project Management** - Create, start, stop, restart projects
- ✅ **Docker Integration** - Full Docker container management
- ✅ **Web Terminal** - SSH-like terminal access
- ✅ **File Manager** - Upload and manage files
- ✅ **Domain Management** - Map custom domains to projects
- ✅ **Database Support** - SQLite, PostgreSQL, MySQL management
- ✅ **SSL/TLS** - HTTPS support with Let's Encrypt integration
- ✅ **Automated Backups** - Daily backups with retention policy
- ✅ **System Monitoring** - Real-time CPU, RAM, Disk monitoring
- ✅ **Project Logs** - View project output and debug logs

### Technical Stack
- **Backend**: FastAPI (Python 3.11)
- **Frontend**: Modern HTML5 + CSS3 + Vanilla JavaScript
- **Database**: SQLite (default) or PostgreSQL
- **Containerization**: Docker & Docker Compose
- **Reverse Proxy**: Nginx with SSL/TLS
- **Authentication**: JWT with bcrypt password hashing

### Design Features
- 🎨 **Modern UI** - Neon mint theme with glassmorphism
- 📱 **Responsive Design** - Works on desktop, tablet, mobile
- ⚡ **Lightweight** - No heavy frameworks, pure vanilla JavaScript
- 🔐 **Secure** - JWT auth, password hashing, CORS protection
- 🚀 **Fast** - Optimized for performance

---

## 🚀 Quick Start

### One-Command Installation

```bash
# Download and run installer
curl -fsSL https://your-repo/install.sh | sudo bash
```

That's it! The installer will:
1. Check system requirements
2. Install Docker & dependencies
3. Deploy containers
4. Configure SSL
5. Set up automated backups
6. Create systemd service

### Manual Installation (5 Steps)

```bash
# 1. Update system
sudo apt-get update && sudo apt-get upgrade -y

# 2. Install Docker
curl -fsSL https://get.docker.com | sudo sh

# 3. Clone repository
sudo mkdir -p /opt/pdcloud
cd /opt/pdcloud
git clone <repo-url> .

# 4. Configure
sudo cp .env.example .env
# Edit .env and change SECRET_KEY

# 5. Start
sudo docker-compose up -d
```

### Access Application

Open your browser:
```
https://localhost
```

**First Time:**
1. Accept SSL warning (self-signed certificate)
2. Click "Register" tab
3. Create admin account
4. Login with your credentials
5. Start managing projects!

---

## 📖 Documentation

### Full Setup Guide
See [SETUP_GUIDE.md](SETUP_GUIDE.md) for:
- Complete installation instructions
- Configuration options
- API documentation
- Troubleshooting guide
- Security best practices

### Quick Reference

| Task | Command |
|------|---------|
| View logs | `sudo docker-compose logs -f` |
| Restart services | `sudo docker-compose restart` |
| Stop services | `sudo systemctl stop pdcloud` |
| Create backup | `cd /opt/pdcloud && bash backup.sh` |
| Update app | `cd /opt/pdcloud && bash update.sh` |
| Monitor health | `python3 monitor.py` |

---

## 🎯 Use Cases

### 1. Web Applications
- Host Node.js, Python Flask, Django apps
- Manage multiple projects on one server
- Scale easily with Docker

### 2. Portfolio & Blogs
- Host static websites
- Custom domains for each project
- Automatic SSL certificates

### 3. Microservices
- Deploy multiple services
- Docker container management
- Easy start/stop/restart

### 4. Learning & Development
- Practice DevOps
- Learn Docker & containerization
- Build deployment skills

### 5. Small Business
- Cost-effective hosting
- Self-hosted = complete control
- Privacy-focused solution

---

## 📊 Dashboard Walkthrough

### Main Dashboard
```
┌─────────────────────────────────────┐
│ PD Cloud Personal                   │
├─────────────────────────────────────┤
│ CPU: 25%  │ RAM: 45%  │ Disk: 60%  │
├─────────────────────────────────────┤
│ Running Projects: 3 / 5             │
├─────────────────────────────────────┤
│ Server Info:                        │
│ • Hostname: my-server               │
│ • OS: Ubuntu 24.04 LTS              │
│ • Uptime: 30 days                   │
└─────────────────────────────────────┘
```

### Projects Management
```
Projects List:
├── My Web App (Node.js, Port 3000) - Running ✓
├── API Server (Python, Port 5000) - Running ✓
├── Blog (Static HTML, Port 3001) - Stopped ✗
└── Database (PostgreSQL) - Running ✓

Actions: Start | Stop | Restart | Delete | Logs | Edit
```

### Terminal Access
```
$ Web terminal for server access
$ Run commands directly from browser
$ View output in real-time
```

---

## 🔐 Security Features

✓ **JWT Authentication** - Secure token-based auth
✓ **Password Hashing** - bcrypt with salt
✓ **HTTPS/SSL** - Encrypted communication
✓ **CORS Protection** - Prevents unauthorized access
✓ **Rate Limiting** - DDoS protection
✓ **Firewall Rules** - UFW integration
✓ **Backup Encryption** - Secure backup files
✓ **Input Validation** - Protection against injection

---

## 🛠️ System Architecture

```
┌─────────────────────────────────────────────┐
│           NGINX Reverse Proxy               │
│   (Port 80/443, SSL/TLS, Rate Limiting)    │
└─────────────────────────────────────────────┘
              ↓                ↓
    ┌──────────────────┐  ┌──────────────────┐
    │  Frontend (SPA)  │  │  FastAPI Backend │
    │  - Dashboard     │  │  - REST API      │
    │  - File Manager  │  │  - Auth & JWT    │
    │  - Terminal UI   │  │  - Docker Mgmt   │
    └──────────────────┘  └──────────────────┘
                               ↓
                    ┌──────────────────┐
                    │  SQLite Database │
                    │  - Projects      │
                    │  - Users         │
                    │  - Domains       │
                    └──────────────────┘
                               ↓
                    ┌──────────────────┐
                    │  Docker Daemon   │
                    │  - Containers    │
                    │  - Images        │
                    │  - Networks      │
                    └──────────────────┘
```

---

## 📁 Project Structure

```
/opt/pdcloud/
├── main.py                 # FastAPI backend
├── index.html             # Dashboard (SPA)
├── login.html             # Authentication UI
├── requirements.txt       # Python dependencies
├── docker-compose.yml     # Docker configuration
├── Dockerfile.backend     # API container image
├── nginx.conf            # Web server config
├── .env                  # Configuration (create from .env.example)
├── .env.example          # Config template
├── install.sh            # Installation script
├── update.sh             # Update script
├── backup.sh             # Backup script
├── monitor.py            # Health monitoring
├── SETUP_GUIDE.md        # Full documentation
├── README.md             # This file
├── data/                 # Database & persistent data
├── backups/              # Automated backups
├── ssl/                  # SSL certificates
├── html/                 # Static files
└── logs/                 # Application logs
```

---

## 🐛 Troubleshooting

### Can't access dashboard
```bash
# Check if services are running
sudo docker-compose ps

# View logs
sudo docker-compose logs -f

# Restart services
sudo docker-compose restart
```

### Database error
```bash
# Reinitialize database
sudo docker-compose exec pdcloud-api python3 -c "
from main import Base, engine
Base.metadata.create_all(bind=engine)
"
```

### Port already in use
```bash
# Find what's using port 80/443
sudo lsof -i :80
sudo lsof -i :443

# Stop conflicting service
sudo systemctl stop <service-name>
```

### High memory usage
```bash
# Check container memory
sudo docker stats

# Limit memory in docker-compose.yml
# pdcloud-api:
#   mem_limit: 1g
```

For more troubleshooting, see [SETUP_GUIDE.md](SETUP_GUIDE.md#troubleshooting)

---

## 📋 Requirements

### System
- Ubuntu 24.04 LTS
- 2+ CPU cores
- 2GB+ RAM
- 10GB+ free disk space

### Network
- Open ports: 80, 443, 22 (SSH)
- Stable internet connection

### Software (Installed automatically)
- Docker & Docker Compose
- Python 3.11+
- Nginx
- OpenSSL

---

## 🔄 Automatic Features

### Daily Backup
- Time: 2:00 AM daily
- Location: `/opt/pdcloud/backups/`
- Retention: Last 30 backups
- Script: `backup.sh`

### System Monitoring
- Real-time CPU, RAM, Disk monitoring
- Health checks every 30 seconds
- Automatic container restart on failure

### SSL Certificate Renewal
- Let's Encrypt automation ready
- Manual self-signed certificates included

---

## 📚 Useful Commands

```bash
# Docker Compose
docker-compose ps              # Show container status
docker-compose logs -f         # View logs
docker-compose restart         # Restart all services
docker-compose down            # Stop all services
docker-compose up -d           # Start all services

# System Service
systemctl start pdcloud        # Start services
systemctl stop pdcloud         # Stop services
systemctl restart pdcloud      # Restart services
systemctl status pdcloud       # Check status

# Monitoring
python3 monitor.py             # Run health check
df -h                         # Disk usage
free -h                       # Memory usage
top                           # Process monitor
htop                          # Better process monitor
```

---

## 🚀 Performance Tips

1. **Use SSD** - Better performance for database
2. **2+ cores** - Better request handling
3. **4GB+ RAM** - Smoother operation
4. **Monitor logs** - Catch issues early
5. **Regular backups** - Always have a restore point
6. **Keep updated** - Security and performance improvements

---

## 🔄 Update & Maintenance

### Update Application
```bash
cd /opt/pdcloud
sudo bash update.sh
```

### Update System
```bash
sudo apt-get update
sudo apt-get upgrade -y
```

### Create Manual Backup
```bash
cd /opt/pdcloud
sudo bash backup.sh
```

---

## 📞 Support

### Documentation
- Full guide: [SETUP_GUIDE.md](SETUP_GUIDE.md)
- API docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health

### Logs
```bash
# View all logs
sudo docker-compose logs

# Follow logs in real-time
sudo docker-compose logs -f

# View specific service logs
sudo docker-compose logs pdcloud-api
sudo docker-compose logs pdcloud-nginx
```

### Health Check
```bash
sudo python3 /opt/pdcloud/monitor.py
```

---

## 📄 License

This project is provided as-is for personal and commercial use.

---

## 🎉 Get Started Now!

```bash
# One-command install
curl -fsSL https://your-repo/install.sh | sudo bash

# Open browser
# https://localhost

# Register admin account
# Start managing projects!
```

**Happy hosting! 🚀**

---

## Version Info

- **Version**: 1.0.0
- **Release Date**: June 2024
- **License**: MIT
- **Author**: PD Cloud Team

---

## Changelog

### v1.0.0 (Initial Release)
- ✅ Complete FastAPI backend
- ✅ Modern responsive frontend
- ✅ Docker integration
- ✅ Project management
- ✅ Database support
- ✅ Backup system
- ✅ SSL/TLS support
- ✅ System monitoring
- ✅ Web terminal
- ✅ File manager

---

**Made with ❤️ for developers and small businesses**
