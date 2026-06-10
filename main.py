"""
PD Cloud Personal - Self-Hosted Control Panel
Backend API using FastAPI, SQLAlchemy, JWT Authentication
"""

from fastapi import FastAPI, Depends, HTTPException, status, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthCredentials
from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, Float, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel, EmailStr
from datetime import datetime, timedelta
from passlib.context import CryptContext
import jwt
import docker
import os
import psutil
import subprocess
import json
from typing import Optional, List

# ============================================================================
# DATABASE SETUP
# ============================================================================

DATABASE_URL = "sqlite:///./pdcloud.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# ============================================================================
# SECURITY
# ============================================================================

SECRET_KEY = os.getenv("SECRET_KEY", "your-super-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(credentials: HTTPAuthCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return username
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

# ============================================================================
# DATABASE MODELS
# ============================================================================

class Admin(Base):
    __tablename__ = "admins"
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)
    email = Column(String, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Project(Base):
    __tablename__ = "projects"
    id = Column(Integer, primary_key=True)
    name = Column(String, index=True)
    project_type = Column(String)  # python, nodejs, php, etc
    description = Column(Text)
    status = Column(String, default="stopped")  # running, stopped, error
    docker_container_id = Column(String, nullable=True)
    port = Column(Integer)
    auto_restart = Column(Boolean, default=True)
    uptime_seconds = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

class Domain(Base):
    __tablename__ = "domains"
    id = Column(Integer, primary_key=True)
    project_id = Column(Integer)
    domain_name = Column(String)
    subdomain = Column(String, nullable=True)
    ssl_enabled = Column(Boolean, default=False)
    ssl_cert_path = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Database(Base):
    __tablename__ = "databases"
    id = Column(Integer, primary_key=True)
    project_id = Column(Integer)
    db_name = Column(String)
    db_type = Column(String)  # sqlite, postgresql, mysql
    db_user = Column(String, nullable=True)
    db_password = Column(String, nullable=True)
    db_host = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Backup(Base):
    __tablename__ = "backups"
    id = Column(Integer, primary_key=True)
    project_id = Column(Integer)
    backup_path = Column(String)
    backup_size = Column(Float)  # in MB
    backup_type = Column(String)  # manual, scheduled
    created_at = Column(DateTime, default=datetime.utcnow)

class SystemLog(Base):
    __tablename__ = "system_logs"
    id = Column(Integer, primary_key=True)
    log_type = Column(String)  # system, project, security
    message = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

# ============================================================================
# PYDANTIC SCHEMAS
# ============================================================================

class AdminLogin(BaseModel):
    username: str
    password: str

class AdminRegister(BaseModel):
    username: str
    password: str
    email: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class ProjectCreate(BaseModel):
    name: str
    project_type: str
    description: Optional[str] = None
    port: int

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    auto_restart: Optional[bool] = None

class ProjectResponse(BaseModel):
    id: int
    name: str
    project_type: str
    status: str
    port: int
    uptime_seconds: int
    auto_restart: bool
    created_at: datetime

class DomainCreate(BaseModel):
    project_id: int
    domain_name: str
    subdomain: Optional[str] = None

class DatabaseCreate(BaseModel):
    project_id: int
    db_name: str
    db_type: str

class SystemStatsResponse(BaseModel):
    hostname: str
    cpu_percent: float
    ram_percent: float
    disk_percent: float
    disk_free_gb: float
    uptime_seconds: int
    projects_running: int
    total_projects: int

# ============================================================================
# FASTAPI APP
# ============================================================================

app = FastAPI(title="PD Cloud Personal", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ============================================================================
# AUTH ENDPOINTS
# ============================================================================

@app.post("/api/auth/register", response_model=TokenResponse)
def register(admin: AdminRegister, db: Session = Depends(get_db)):
    """Register admin (first time only)"""
    existing_admin = db.query(Admin).first()
    if existing_admin:
        raise HTTPException(status_code=400, detail="Admin already exists")
    
    new_admin = Admin(
        username=admin.username,
        password_hash=hash_password(admin.password),
        email=admin.email
    )
    db.add(new_admin)
    db.commit()
    
    access_token = create_access_token(data={"sub": admin.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/api/auth/login", response_model=TokenResponse)
def login(credentials: AdminLogin, db: Session = Depends(get_db)):
    """Login"""
    admin = db.query(Admin).filter(Admin.username == credentials.username).first()
    if not admin or not verify_password(credentials.password, admin.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token(data={"sub": admin.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/api/auth/change-password")
def change_password(
    old_password: str,
    new_password: str,
    db: Session = Depends(get_db),
    current_user: str = Depends(verify_token)
):
    """Change admin password"""
    admin = db.query(Admin).filter(Admin.username == current_user).first()
    if not verify_password(old_password, admin.password_hash):
        raise HTTPException(status_code=401, detail="Invalid old password")
    
    admin.password_hash = hash_password(new_password)
    db.commit()
    return {"message": "Password changed successfully"}

# ============================================================================
# DASHBOARD ENDPOINTS
# ============================================================================

@app.get("/api/dashboard/stats", response_model=SystemStatsResponse)
def get_system_stats(db: Session = Depends(get_db), current_user: str = Depends(verify_token)):
    """Get system statistics"""
    cpu_percent = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    total_projects = db.query(Project).count()
    running_projects = db.query(Project).filter(Project.status == "running").count()
    
    uptime_seconds = int(os.popen("uptime -p").read().split()[1])  # Approximate
    
    return {
        "hostname": os.uname()[1],
        "cpu_percent": cpu_percent,
        "ram_percent": ram.percent,
        "disk_percent": disk.percent,
        "disk_free_gb": disk.free / (1024**3),
        "uptime_seconds": uptime_seconds,
        "projects_running": running_projects,
        "total_projects": total_projects,
    }

# ============================================================================
# PROJECT ENDPOINTS
# ============================================================================

@app.get("/api/projects", response_model=List[ProjectResponse])
def get_projects(db: Session = Depends(get_db), current_user: str = Depends(verify_token)):
    """Get all projects"""
    projects = db.query(Project).all()
    return projects

@app.post("/api/projects", response_model=ProjectResponse)
def create_project(
    project: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: str = Depends(verify_token)
):
    """Create new project"""
    db_project = Project(
        name=project.name,
        project_type=project.project_type,
        description=project.description,
        port=project.port,
        status="stopped"
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

@app.get("/api/projects/{project_id}", response_model=ProjectResponse)
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: str = Depends(verify_token)
):
    """Get project details"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

@app.put("/api/projects/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: int,
    project_update: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: str = Depends(verify_token)
):
    """Update project"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if project_update.name:
        project.name = project_update.name
    if project_update.description:
        project.description = project_update.description
    if project_update.auto_restart is not None:
        project.auto_restart = project_update.auto_restart
    
    db.commit()
    db.refresh(project)
    return project

@app.post("/api/projects/{project_id}/start")
def start_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: str = Depends(verify_token)
):
    """Start project container"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    try:
        client = docker.from_env()
        if project.docker_container_id:
            container = client.containers.get(project.docker_container_id)
            container.start()
        project.status = "running"
        db.commit()
        return {"message": "Project started"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/projects/{project_id}/stop")
def stop_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: str = Depends(verify_token)
):
    """Stop project container"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    try:
        client = docker.from_env()
        if project.docker_container_id:
            container = client.containers.get(project.docker_container_id)
            container.stop()
        project.status = "stopped"
        db.commit()
        return {"message": "Project stopped"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/projects/{project_id}/restart")
def restart_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: str = Depends(verify_token)
):
    """Restart project container"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    try:
        client = docker.from_env()
        if project.docker_container_id:
            container = client.containers.get(project.docker_container_id)
            container.restart()
        project.status = "running"
        db.commit()
        return {"message": "Project restarted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/projects/{project_id}")
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: str = Depends(verify_token)
):
    """Delete project"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    try:
        client = docker.from_env()
        if project.docker_container_id:
            container = client.containers.get(project.docker_container_id)
            container.stop()
            container.remove()
    except:
        pass
    
    db.delete(project)
    db.commit()
    return {"message": "Project deleted"}

# ============================================================================
# DOMAIN ENDPOINTS
# ============================================================================

@app.get("/api/domains")
def get_domains(db: Session = Depends(get_db), current_user: str = Depends(verify_token)):
    """Get all domains"""
    domains = db.query(Domain).all()
    return domains

@app.post("/api/domains")
def create_domain(
    domain: DomainCreate,
    db: Session = Depends(get_db),
    current_user: str = Depends(verify_token)
):
    """Create domain"""
    db_domain = Domain(
        project_id=domain.project_id,
        domain_name=domain.domain_name,
        subdomain=domain.subdomain,
        ssl_enabled=False
    )
    db.add(db_domain)
    db.commit()
    db.refresh(db_domain)
    
    # Generate Nginx config automatically
    subprocess.run(["sudo", "systemctl", "reload", "nginx"], check=False)
    
    return db_domain

@app.delete("/api/domains/{domain_id}")
def delete_domain(
    domain_id: int,
    db: Session = Depends(get_db),
    current_user: str = Depends(verify_token)
):
    """Delete domain"""
    domain = db.query(Domain).filter(Domain.id == domain_id).first()
    if not domain:
        raise HTTPException(status_code=404, detail="Domain not found")
    
    db.delete(domain)
    db.commit()
    subprocess.run(["sudo", "systemctl", "reload", "nginx"], check=False)
    return {"message": "Domain deleted"}

# ============================================================================
# DATABASE ENDPOINTS
# ============================================================================

@app.get("/api/databases")
def get_databases(db: Session = Depends(get_db), current_user: str = Depends(verify_token)):
    """Get all databases"""
    databases = db.query(Database).all()
    return databases

@app.post("/api/databases")
def create_database(
    database: DatabaseCreate,
    db: Session = Depends(get_db),
    current_user: str = Depends(verify_token)
):
    """Create database"""
    db_database = Database(
        project_id=database.project_id,
        db_name=database.db_name,
        db_type=database.db_type
    )
    db.add(db_database)
    db.commit()
    db.refresh(db_database)
    return db_database

@app.delete("/api/databases/{database_id}")
def delete_database(
    database_id: int,
    db: Session = Depends(get_db),
    current_user: str = Depends(verify_token)
):
    """Delete database"""
    database = db.query(Database).filter(Database.id == database_id).first()
    if not database:
        raise HTTPException(status_code=404, detail="Database not found")
    
    db.delete(database)
    db.commit()
    return {"message": "Database deleted"}

# ============================================================================
# BACKUP ENDPOINTS
# ============================================================================

@app.get("/api/backups")
def get_backups(db: Session = Depends(get_db), current_user: str = Depends(verify_token)):
    """Get all backups"""
    backups = db.query(Backup).all()
    return backups

@app.post("/api/backups/{project_id}")
def create_backup(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: str = Depends(verify_token)
):
    """Create backup for project"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    backup_path = f"/backups/{project.name}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.tar.gz"
    
    db_backup = Backup(
        project_id=project_id,
        backup_path=backup_path,
        backup_size=0,
        backup_type="manual"
    )
    db.add(db_backup)
    db.commit()
    db.refresh(db_backup)
    return db_backup

# ============================================================================
# LOGS ENDPOINTS
# ============================================================================

@app.get("/api/logs")
def get_logs(db: Session = Depends(get_db), current_user: str = Depends(verify_token)):
    """Get system logs"""
    logs = db.query(SystemLog).order_by(SystemLog.created_at.desc()).limit(100).all()
    return logs

# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.get("/health")
def health_check():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
