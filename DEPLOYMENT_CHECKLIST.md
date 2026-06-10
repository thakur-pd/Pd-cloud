# PD Cloud Personal - Deployment Checklist

## Pre-Deployment Checklist

### System Requirements ✓
- [ ] Ubuntu 24.04 LTS installed
- [ ] Root or sudo access available
- [ ] Minimum 2GB RAM available
- [ ] Minimum 10GB disk space
- [ ] Internet connection stable
- [ ] Ports 80, 443, 22 available

### Network Setup ✓
- [ ] Server has public IP (if needed)
- [ ] DNS records pointing to server
- [ ] Firewall allows ports 80/443
- [ ] SSH access configured

---

## Installation Steps

### Step 1: Prepare Server (5 minutes)
```bash
# Login as root or with sudo
sudo -i

# Update system
apt-get update && apt-get upgrade -y

# Install basic tools
apt-get install -y curl wget git vim nano
```
✓ Mark as done after completion

### Step 2: Install Docker (10 minutes)
```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
rm get-docker.sh

# Verify installation
docker --version
docker-compose --version
```
✓ Mark as done after both show versions

### Step 3: Create Application Directory (5 minutes)
```bash
# Create directory
mkdir -p /opt/pdcloud
cd /opt/pdcloud

# Create subdirectories
mkdir -p {data,backups,ssl,html,logs}

# Set permissions
chmod -R 755 /opt/pdcloud
```
✓ Verify with: `ls -la /opt/pdcloud`

### Step 4: Copy Application Files (5 minutes)

Copy these files to `/opt/pdcloud/`:
- [ ] `main.py` - Backend API
- [ ] `index.html` - Dashboard
- [ ] `login.html` - Authentication
- [ ] `requirements.txt` - Dependencies
- [ ] `docker-compose.yml` - Docker config
- [ ] `Dockerfile.backend` - Backend image
- [ ] `nginx.conf` - Web server config
- [ ] `.env.example` - Config template
- [ ] `install.sh` - Installation script
- [ ] `backup.sh` - Backup script
- [ ] `update.sh` - Update script
- [ ] `monitor.py` - Monitoring script
- [ ] `README.md` - Documentation
- [ ] `SETUP_GUIDE.md` - Full guide

### Step 5: Generate Configuration (5 minutes)
```bash
cd /opt/pdcloud

# Copy and edit .env
cp .env.example .env

# Generate secure SECRET_KEY
python3 -c 'import secrets; print("SECRET_KEY=" + secrets.token_urlsafe(32))' >> secret.txt
cat secret.txt

# Edit .env and paste the SECRET_KEY value
nano .env

# Delete temp file
rm secret.txt
```
✓ Verify: `cat .env | grep SECRET_KEY`

### Step 6: Generate SSL Certificates (5 minutes)
```bash
cd /opt/pdcloud

# Generate self-signed certificate (valid for 365 days)
openssl req -x509 -newkey rsa:4096 \
  -keyout ssl/key.pem \
  -out ssl/cert.pem \
  -days 365 -nodes \
  -subj "/C=IN/ST=Delhi/L=Delhi/O=PDCloud/CN=localhost"

# Verify
ls -la ssl/
```
✓ Should show `cert.pem` and `key.pem`

### Step 7: Start Docker Containers (10 minutes)
```bash
cd /opt/pdcloud

# Build and start containers
docker-compose up -d

# Wait for containers to start
sleep 10

# Check status
docker-compose ps

# View logs
docker-compose logs pdcloud-api
```
✓ Both containers should show "Up"

### Step 8: Initialize Database (5 minutes)
```bash
# Initialize database tables
docker-compose exec -T pdcloud-api python3 << 'EOF'
import sys
sys.path.insert(0, '/app')
from main import Base, engine
Base.metadata.create_all(bind=engine)
print("✓ Database initialized successfully!")
EOF
```
✓ Should show success message

### Step 9: Configure Firewall (5 minutes)
```bash
# If UFW is active
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 443/tcp
ufw reload

# Or if using iptables
iptables -A INPUT -p tcp --dport 22 -j ACCEPT
iptables -A INPUT -p tcp --dport 80 -j ACCEPT
iptables -A INPUT -p tcp --dport 443 -j ACCEPT
```
✓ Test with: `ufw status` (if using UFW)

### Step 10: Create Systemd Service (5 minutes)
```bash
# Create service file
sudo tee /etc/systemd/system/pdcloud.service > /dev/null << EOF
[Unit]
Description=PD Cloud Personal Control Panel
After=docker.service
Requires=docker.service

[Service]
Type=forking
WorkingDirectory=/opt/pdcloud
ExecStart=/usr/bin/docker-compose up -d
ExecStop=/usr/bin/docker-compose down
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Enable and start service
systemctl daemon-reload
systemctl enable pdcloud.service
systemctl start pdcloud.service

# Verify
systemctl status pdcloud.service
```
✓ Should show "active (running)"

### Step 11: Setup Automated Backups (5 minutes)
```bash
# Make backup script executable
chmod +x /opt/pdcloud/backup.sh

# Add to crontab (daily at 2 AM)
(crontab -l 2>/dev/null; echo "0 2 * * * /opt/pdcloud/backup.sh") | crontab -

# Verify
crontab -l | grep backup
```
✓ Should show the backup cron job

### Step 12: Test Access (10 minutes)
```bash
# Test API health
curl -k https://localhost/health

# Or from another machine:
curl -k https://your-server-ip/health

# Test UI accessibility
# Open browser: https://localhost or https://your-server-ip
```
✓ Should return `{"status":"ok"}`

---

## First Login Setup (10 minutes)

1. **Open Browser**
   ```
   https://localhost
   ```
   (Accept SSL warning - it's self-signed)

2. **Register Admin Account**
   - Click "Register" tab
   - Username: `admin` (or preferred)
   - Email: `your-email@example.com`
   - Password: Strong password (8+ chars)
   - Click "Create Account"

3. **Verify Login**
   - You should be redirected to dashboard
   - See system stats
   - Navigation menu visible

4. **Initial Settings**
   - Go to Settings
   - Change password (optional but recommended)
   - Note down your admin credentials

---

## Post-Deployment Configuration

### SSL Certificate (Production)
```bash
# Using Let's Encrypt (Recommended)
apt-get install certbot python3-certbot-nginx -y

# Generate certificate
certbot certonly --standalone -d yourdomain.com

# Update nginx.conf with paths
sudo nano /opt/pdcloud/nginx.conf
# Change:
# ssl_certificate /etc/nginx/ssl/cert.pem;
# To: /etc/letsencrypt/live/yourdomain.com/fullchain.pem
# ssl_certificate_key /etc/nginx/ssl/key.pem;
# To: /etc/letsencrypt/live/yourdomain.com/privkey.pem;

# Restart
docker-compose restart pdcloud-nginx
```

### Domain Configuration
```bash
# Edit nginx.conf
nano /opt/pdcloud/nginx.conf

# Find: server_name _;
# Replace with: server_name yourdomain.com;

# Reload nginx
docker-compose restart pdcloud-nginx
```

### Performance Tuning
```bash
# Edit docker-compose.yml
nano /opt/pdcloud/docker-compose.yml

# Increase workers (for high traffic)
# environment:
#   - API_WORKERS=8  # Increase based on CPU cores

# Set memory limits
# pdcloud-api:
#   mem_limit: 2g
#   memswap_limit: 3g

# Apply changes
docker-compose down
docker-compose up -d
```

---

## Verification Checklist

After deployment, verify everything works:

### Services Running
- [ ] `systemctl status pdcloud` - shows "active"
- [ ] `docker-compose ps` - shows both containers "Up"
- [ ] `curl http://localhost:8000/health` - returns `{"status":"ok"}`

### Database
- [ ] `/opt/pdcloud/data/pdcloud.db` - file exists
- [ ] Can login with registered admin account
- [ ] Dashboard shows system stats

### Web Access
- [ ] Can access https://localhost
- [ ] Can see login page
- [ ] Can login and access dashboard
- [ ] Can see all menu items

### Firewall
- [ ] Port 80 accessible from outside
- [ ] Port 443 accessible from outside
- [ ] Port 22 (SSH) accessible

### Backups
- [ ] Backup script exists: `/opt/pdcloud/backup.sh`
- [ ] Cron job running: `crontab -l | grep backup`
- [ ] `/opt/pdcloud/backups/` directory exists

---

## Daily Operations

### Monitoring Health
```bash
# Check service status
systemctl status pdcloud

# View container logs
docker-compose logs -f

# Run health check
python3 /opt/pdcloud/monitor.py
```

### Managing Projects
1. Dashboard → Projects
2. Click "+ New Project"
3. Fill details and create
4. Use Start/Stop/Restart buttons

### Creating Backups
```bash
# Manual backup
cd /opt/pdcloud && bash backup.sh

# Restore from backup
tar -xzf backups/pdcloud_backup_YYYYMMDD.tar.gz -C /
```

### Viewing Logs
```bash
# All containers
docker-compose logs

# Specific container
docker-compose logs pdcloud-api
docker-compose logs pdcloud-nginx

# Follow in real-time
docker-compose logs -f
```

---

## Maintenance Schedule

### Daily
- [ ] Check dashboard for alerts
- [ ] Monitor system resources

### Weekly  
- [ ] Review logs for errors
- [ ] Verify backup completion
- [ ] Test a restore

### Monthly
- [ ] Update system packages
- [ ] Update Docker images
- [ ] Review firewall rules
- [ ] Security audit

### Quarterly
- [ ] Full system backup
- [ ] SSL certificate check
- [ ] Performance review
- [ ] Documentation update

---

## Troubleshooting Guide

### Services Won't Start
```bash
# Check logs
docker-compose logs

# Restart services
docker-compose restart

# Full restart
docker-compose down && docker-compose up -d
```

### Can't Access Dashboard
```bash
# Check if containers running
docker ps

# Check firewall
sudo ufw status
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Check port binding
sudo netstat -tulpn | grep 80
```

### High CPU/Memory Usage
```bash
# Check container stats
docker stats

# View process info
htop

# Limit resources in docker-compose.yml
```

### Database Errors
```bash
# Reinitialize database
docker-compose exec pdcloud-api python3 -c "
from main import Base, engine
Base.metadata.create_all(bind=engine)
"

# Restart API
docker-compose restart pdcloud-api
```

---

## Security Checklist

- [ ] Changed default password
- [ ] SSL/TLS enabled
- [ ] Firewall configured properly
- [ ] Automatic backups enabled
- [ ] Regular backups tested
- [ ] System packages updated
- [ ] Only necessary ports open
- [ ] SSH key authentication enabled
- [ ] Fail2ban or similar installed (optional)
- [ ] Regular security updates applied

---

## Useful Commands Quick Reference

```bash
# Service Management
systemctl start pdcloud          # Start
systemctl stop pdcloud           # Stop
systemctl restart pdcloud        # Restart
systemctl status pdcloud         # Status

# Docker
docker-compose ps               # Container status
docker-compose logs -f          # View logs
docker-compose restart          # Restart all
docker-compose down             # Stop all
docker ps                        # List running containers

# System
df -h                           # Disk usage
free -h                         # Memory usage
htop                            # Process monitor
ufw allow 80                    # Allow port 80
ufw status                      # Firewall status

# Files
cd /opt/pdcloud                 # Go to app directory
nano .env                       # Edit config
bash backup.sh                  # Create backup
bash update.sh                  # Update app
python3 monitor.py              # Run health check
```

---

## Support Resources

### Documentation
- README: `/opt/pdcloud/README.md`
- Setup Guide: `/opt/pdcloud/SETUP_GUIDE.md`
- API Docs: `http://localhost:8000/docs`

### Logs
- Docker logs: `docker-compose logs`
- System logs: `/var/log/docker.log`
- Application: `docker-compose logs pdcloud-api`

### Health Check
```bash
python3 /opt/pdcloud/monitor.py
```

---

## Final Checklist

Before declaring deployment complete:

- [ ] All services running (`systemctl status pdcloud`)
- [ ] Can access dashboard (https://localhost)
- [ ] Can login with admin credentials
- [ ] System stats displaying correctly
- [ ] Can create a test project
- [ ] Backups configured and working
- [ ] SSL certificates in place
- [ ] Firewall properly configured
- [ ] Monitoring working
- [ ] Documentation reviewed

---

## 🎉 Deployment Complete!

Congratulations! PD Cloud Personal is now running.

**Next Steps:**
1. Start managing projects
2. Configure custom domain
3. Set up Let's Encrypt SSL
4. Invite team members
5. Monitor performance

**Quick Links:**
- Dashboard: https://localhost
- API Docs: http://localhost:8000/docs
- Full Guide: `/opt/pdcloud/SETUP_GUIDE.md`

---

**Happy hosting! 🚀**
