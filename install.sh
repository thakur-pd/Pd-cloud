#!/bin/bash

# PD Cloud Personal - Complete Setup Script
# Usage: bash install.sh

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# ============================================================
# FUNCTIONS
# ============================================================

print_header() {
    echo -e "\n${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}\n"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

check_command() {
    if ! command -v $1 &> /dev/null; then
        return 1
    fi
    return 0
}

# ============================================================
# MAIN INSTALLATION
# ============================================================

print_header "PD Cloud Personal - Installation Script"

# Check if running as root
if [[ $EUID -ne 0 ]]; then
    print_error "This script must be run as root"
    exit 1
fi

print_info "Starting PD Cloud Personal installation..."

# ============================================================
# 1. Check System Requirements
# ============================================================

print_header "Step 1: Checking System Requirements"

# Check Ubuntu version
if [[ ! -f /etc/os-release ]]; then
    print_error "Cannot detect OS"
    exit 1
fi

source /etc/os-release
if [[ "$VERSION_ID" != "24.04" ]]; then
    print_warning "Detected Ubuntu $VERSION_ID (Expected 24.04)"
fi

print_success "Ubuntu detected"

# Check required commands
required_commands=("curl" "wget" "git")
for cmd in "${required_commands[@]}"; do
    if check_command "$cmd"; then
        print_success "$cmd is installed"
    else
        print_error "$cmd is not installed. Installing..."
        apt-get install -y "$cmd" > /dev/null
    fi
done

# Check disk space
available_space=$(df /var | awk 'NR==2 {print $4}')
if [ $available_space -lt 5242880 ]; then
    print_warning "Less than 5GB disk space available"
else
    print_success "Sufficient disk space available ($(($available_space/1048576))GB)"
fi

# ============================================================
# 2. Update System
# ============================================================

print_header "Step 2: Updating System Packages"

apt-get update -qq
apt-get upgrade -y -qq
print_success "System packages updated"

# ============================================================
# 3. Install Docker & Docker Compose
# ============================================================

print_header "Step 3: Installing Docker & Docker Compose"

if check_command docker; then
    print_success "Docker is already installed ($(docker --version))"
else
    print_info "Installing Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
    rm get-docker.sh
    print_success "Docker installed"
fi

if check_command docker-compose; then
    print_success "Docker Compose is already installed ($(docker-compose --version))"
else
    print_info "Installing Docker Compose..."
    curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose
    print_success "Docker Compose installed"
fi

# ============================================================
# 4. Install Python & Dependencies
# ============================================================

print_header "Step 4: Installing Python & Dependencies"

if check_command python3; then
    print_success "Python 3 is already installed ($(python3 --version))"
else
    print_info "Installing Python 3..."
    apt-get install -y python3 python3-pip python3-venv -qq
    print_success "Python 3 installed"
fi

# ============================================================
# 5. Create Installation Directory
# ============================================================

print_header "Step 5: Setting Up Directory Structure"

INSTALL_DIR="/opt/pdcloud"

if [ -d "$INSTALL_DIR" ]; then
    print_warning "$INSTALL_DIR already exists"
else
    mkdir -p "$INSTALL_DIR"
    print_success "Created $INSTALL_DIR"
fi

cd "$INSTALL_DIR"

# Create necessary directories
mkdir -p {data,backups,ssl,html,logs}
print_success "Directory structure created"

# ============================================================
# 6. Generate SSL Certificates
# ============================================================

print_header "Step 6: Generating Self-Signed SSL Certificates"

if [ ! -f "ssl/cert.pem" ] || [ ! -f "ssl/key.pem" ]; then
    print_info "Generating self-signed certificates..."
    openssl req -x509 -newkey rsa:4096 -keyout ssl/key.pem -out ssl/cert.pem -days 365 -nodes \
        -subj "/C=IN/ST=Delhi/L=Delhi/O=PDCloud/CN=localhost" 2>/dev/null
    print_success "SSL certificates generated"
    print_warning "Note: These are self-signed. Use Let's Encrypt for production"
else
    print_success "SSL certificates already exist"
fi

# ============================================================
# 7. Create Configuration Files
# ============================================================

print_header "Step 7: Creating Configuration Files"

# Generate SECRET_KEY
SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')

# Create .env file
cat > .env << EOF
# PD Cloud Personal Configuration
SECRET_KEY=$SECRET_KEY
DEBUG=False
DATABASE_URL=sqlite:////data/pdcloud.db
API_HOST=0.0.0.0
API_PORT=8000
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
DOCKER_SOCKET=/var/run/docker.sock
BACKUP_PATH=/data/backups
BACKUP_RETENTION_DAYS=30
LOG_LEVEL=INFO
ENABLE_MONITORING=True
MONITORING_INTERVAL=300
SSL_ENABLED=True
EOF

print_success ".env file created"

# ============================================================
# 8. Deploy Docker Containers
# ============================================================

print_header "Step 8: Starting Docker Containers"

print_info "Building and starting containers..."
docker-compose up -d

# Wait for containers to be ready
print_info "Waiting for services to start..."
sleep 10

# Check if containers are running
if docker ps | grep -q pdcloud-api; then
    print_success "FastAPI backend is running"
else
    print_error "FastAPI backend failed to start"
    docker logs pdcloud-api
    exit 1
fi

if docker ps | grep -q pdcloud-nginx; then
    print_success "Nginx reverse proxy is running"
else
    print_error "Nginx failed to start"
    docker logs pdcloud-nginx
    exit 1
fi

# ============================================================
# 9. Initialize Database
# ============================================================

print_header "Step 9: Initializing Database"

print_info "Creating database tables..."
docker-compose exec -T pdcloud-api python3 -c "
import sys
sys.path.insert(0, '/app')
from main import Base, engine
Base.metadata.create_all(bind=engine)
print('Database initialized successfully')
" || print_warning "Database already initialized"

print_success "Database initialized"

# ============================================================
# 10. Configure Firewall (if ufw is active)
# ============================================================

print_header "Step 10: Configuring Firewall"

if check_command ufw; then
    if ufw status | grep -q "Status: active"; then
        print_info "UFW firewall is active"
        ufw allow 22/tcp > /dev/null 2>&1 || true
        ufw allow 80/tcp > /dev/null 2>&1 || true
        ufw allow 443/tcp > /dev/null 2>&1 || true
        print_success "Firewall rules configured"
    else
        print_warning "UFW firewall is not active"
    fi
else
    print_warning "UFW not installed"
fi

# ============================================================
# 11. Create System Service (Optional)
# ============================================================

print_header "Step 11: Creating System Service"

cat > /etc/systemd/system/pdcloud.service << EOF
[Unit]
Description=PD Cloud Personal Control Panel
After=docker.service
Requires=docker.service

[Service]
Type=forking
WorkingDirectory=$INSTALL_DIR
ExecStart=/usr/bin/docker-compose up -d
ExecStop=/usr/bin/docker-compose down
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable pdcloud.service
print_success "System service created"

# ============================================================
# 12. Create Backup Script
# ============================================================

print_header "Step 12: Setting Up Automated Backups"

cat > "$INSTALL_DIR/backup.sh" << 'EOF'
#!/bin/bash
BACKUP_DIR="/opt/pdcloud/backups"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/pdcloud_backup_$DATE.tar.gz"

mkdir -p "$BACKUP_DIR"
tar -czf "$BACKUP_FILE" /opt/pdcloud/data
echo "Backup created: $BACKUP_FILE"

# Keep only last 30 backups
ls -t "$BACKUP_DIR"/pdcloud_backup_*.tar.gz | tail -n +31 | xargs -r rm
EOF

chmod +x "$INSTALL_DIR/backup.sh"

# Add to crontab for daily backups
(crontab -l 2>/dev/null | grep -v "pdcloud/backup.sh"; echo "0 2 * * * $INSTALL_DIR/backup.sh") | crontab -
print_success "Backup script installed (daily at 2 AM)"

# ============================================================
# 13. Create Update Script
# ============================================================

print_header "Step 13: Creating Update Script"

cat > "$INSTALL_DIR/update.sh" << 'EOF'
#!/bin/bash
cd /opt/pdcloud
docker-compose pull
docker-compose down
docker-compose up -d
docker-compose exec -T pdcloud-api python3 -c "
from main import Base, engine
Base.metadata.create_all(bind=engine)
"
echo "PD Cloud Personal updated successfully"
EOF

chmod +x "$INSTALL_DIR/update.sh"
print_success "Update script created"

# ============================================================
# 14. Display Summary
# ============================================================

print_header "Installation Complete! ✓"

echo -e "${GREEN}PD Cloud Personal is now running!${NC}\n"

echo -e "${BLUE}Access Information:${NC}"
echo -e "  Web URL:      http://localhost or https://localhost"
echo -e "  API URL:      http://localhost:8000/api"
echo -e "  API Docs:     http://localhost:8000/docs\n"

echo -e "${BLUE}Initial Login:${NC}"
echo -e "  • On first access, you'll be redirected to register"
echo -e "  • Create your admin username and password"
echo -e "  • After registration, login with your credentials\n"

echo -e "${BLUE}Useful Commands:${NC}"
echo -e "  View logs:           docker-compose logs -f pdcloud-api"
echo -e "  Restart services:    systemctl restart pdcloud"
echo -e "  Update:              cd /opt/pdcloud && bash update.sh"
echo -e "  Backup:              cd /opt/pdcloud && bash backup.sh"
echo -e "  Stop services:       systemctl stop pdcloud"
echo -e "  Start services:      systemctl start pdcloud\n"

echo -e "${BLUE}Directory Structure:${NC}"
echo -e "  /opt/pdcloud/          - Installation directory"
echo -e "  /opt/pdcloud/data/     - Database & data"
echo -e "  /opt/pdcloud/backups/  - Backup files"
echo -e "  /opt/pdcloud/ssl/      - SSL certificates"
echo -e "  /opt/pdcloud/logs/     - Application logs\n"

echo -e "${YELLOW}Important Notes:${NC}"
echo -e "  1. Change the SECRET_KEY in .env file"
echo -e "  2. Replace self-signed SSL with Let's Encrypt"
echo -e "  3. Configure domain name in nginx.conf"
echo -e "  4. Set up DNS records"
echo -e "  5. Enable automatic backups (already configured)\n"

echo -e "${BLUE}Next Steps:${NC}"
echo -e "  1. Open browser: https://localhost"
echo -e "  2. Accept SSL warning (self-signed certificate)"
echo -e "  3. Register admin account"
echo -e "  4. Start creating projects!\n"

print_success "Installation finished successfully!"
