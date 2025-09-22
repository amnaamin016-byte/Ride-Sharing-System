# Multi-Agent Ride Sharing System - Complete Setup Guide

**A comprehensive guide to set up the LLM-powered Multi-Agent Ride Sharing System on your machine**

---

## 📋 Table of Contents

<a href="#1-system-requirements">System Requirements</a> <br>
<a href="#2-prerequisites-installation">Prerequisites Installation</a><br>
<a href="##3-project-setup">Project Setup</a><br>
<a href="#4-environment-configuration">Environment Configuration</a><br>
<a href="#5-running-the-application">Running the Application</a><br>
<a href="#6-testing-the-setup">Testing the Setup</a><br>
<a href="#7-docker-setup-alternative">Docker Setup (Alternative)</a><br>
<a href="#8-troubleshooting">Troubleshooting</a><br>

---

## 1. System Requirements

### Minimum Requirements
- **Operating System**: Windows 10+, macOS 10.15+, or Linux (Ubuntu 18.04+)
- **RAM**: 8GB minimum (16GB+ recommended for optimal performance)
- **CPU**: 4+ cores (8+ cores recommended)
- **Storage**: 20GB free space (for models and dependencies)
- **Internet**: Required for initial setup and model download

### Recommended Requirements
- **RAM**: 16GB+ (for Llama 3.3 70B model)
- **CPU**: 8+ cores with good single-core performance
- **Storage**: 50GB+ SSD storage
- **GPU**: Optional, but NVIDIA GPU with 8GB+ VRAM can accelerate inference

---



## 2. Prerequisites Installation

### Step 2.1: Install Python 3.11+

#### Windows:
```bash
# Download Python from https://www.python.org/downloads/
# Or use chocolatey:
choco install python311

# Verify installation
python --version
pip --version
```

#### macOS:
```bash
# Using Homebrew (recommended):
brew install python@3.11

# Or download from https://www.python.org/downloads/

# Verify installation
python3 --version
pip3 --version
```

#### Linux (Ubuntu/Debian):
```bash
# Update package list
sudo apt update

# Install Python 3.11
sudo apt install python3.11 python3.11-pip python3.11-venv

# Verify installation
python3.11 --version
pip3.11 --version
```

### Step 2.2: Install Ollama

#### Windows:
```bash
# Download and install from https://ollama.ai/download/windows
# Or use PowerShell:
Invoke-WebRequest -Uri https://ollama.ai/install.ps1 -OutFile install.ps1; .\install.ps1

# Verify installation
ollama --version
```

#### macOS:
```bash
# Download from https://ollama.ai/download/mac
# Or use curl:
curl -fsSL https://ollama.ai/install.sh | sh

# Verify installation
ollama --version
```


#### Linux:
```bash
# Install using curl:
curl -fsSL https://ollama.ai/install.sh | sh

# Or download binary manually from https://ollama.ai/download/linux

# Verify installation
ollama --version
```






### Step 2.3: Install Git (if not already installed)

#### Windows:
```bash
# Download from https://git-scm.com/download/win
# Or use chocolatey:
choco install git
```

#### macOS:
```bash
# Using Homebrew:
brew install git

# Or install Xcode Command Line Tools:
xcode-select --install
```

#### Linux:
```bash
# Ubuntu/Debian:
sudo apt install git

# CentOS/RHEL:
sudo yum install git
```

### Step 2.4: Install Docker (Optional, for containerized setup)

#### Windows:
```bash
# Download Docker Desktop from https://www.docker.com/products/docker-desktop/
# Follow the installation wizard
```

#### macOS:
```bash
# Download Docker Desktop from https://www.docker.com/products/docker-desktop/
# Or use Homebrew:
brew install --cask docker
```

#### Linux:
```bash
# Ubuntu/Debian:
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Add user to docker group:
sudo usermod -aG docker $USER
newgrp docker

# Install Docker Compose:
sudo apt install docker-compose-plugin
```

---

## 3. Project Setup

### Step 3.1: Clone or Download the Project

**Option A: Clone from Repository (if available):**
```bash
git clone <repository-url>
cd ride-sharing-system
```

**Option B: Create Project from Scratch:**
```bash
# Create project directory
mkdir ride-sharing-system
cd ride-sharing-system

# Create project structure
mkdir -p agents config models services gateway utils middleware tests demo docs logs
mkdir -p agents/__pycache__ config/__pycache__ models/__pycache__

# Create __init__.py files
touch agents/__init__.py config/__init__.py models/__init__.py
touch services/__init__.py gateway/__init__.py utils/__init__.py
touch middleware/__init__.py tests/__init__.py
```

### Step 3.2: Create and Activate Virtual Environment

#### Windows:
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Verify activation (should show (venv) in prompt)
where python
```

#### macOS/Linux:
```bash
# Create virtual environment
python3.11 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Verify activation (should show (venv) in prompt)
which python
```

### Step 3.3: Install Python Dependencies

**Create requirements.txt:**
```txt
# Core Framework
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
python-dotenv==1.0.0

# Multi-Agent Framework
crewai==0.28.8
langchain-community==0.0.38

# HTTP Client & Testing
httpx==0.25.2
requests==2.31.0

# Testing Framework
pytest==7.4.3
pytest-asyncio==0.21.1
pytest-cov==4.1.0

# Caching & Storage
redis==5.0.1

# Utilities
python-dateutil==2.8.2
pytz==2023.3

# Development Tools
black==23.11.0
flake8==6.1.0
isort==5.12.0

# Optional: For production deployment
gunicorn==21.2.0
```

**Install dependencies:**
```bash
# Install all dependencies
pip install -r requirements.txt

# Upgrade pip if needed
pip install --upgrade pip

# Verify key installations
python -c "import fastapi; print('FastAPI:', fastapi.__version__)"
python -c "import crewai; print('CrewAI installed successfully')"
```

### Step 3.4: Download and Setup Llama Model

```bash
# Start Ollama service
ollama serve

# In a new terminal, download the model
# Option 1: Full model (best quality, requires 16GB+ RAM)
ollama pull llama3.3:70b-instruct

# Option 2: Medium model (good balance, requires 8GB+ RAM)
ollama pull llama3.3:8b-instruct

# Option 3: Small model (basic quality, requires 4GB+ RAM)
ollama pull llama3.3:3b-instruct

# Verify model installation
ollama list

# Test the model
ollama run llama3.3:70b-instruct "Hello, are you working correctly?"
```

---

## 4. Environment Configuration

### Step 4.1: Create Environment File

**Create .env file in project root:**
```bash
# Ollama Configuration
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama3.3:70b-instruct

# Redis Configuration (optional)
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=false

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/app.log

# Performance
MAX_WORKERS=4
TIMEOUT_SECONDS=60

# Rate Limiting
RATE_LIMIT_REQUESTS=50
RATE_LIMIT_WINDOW=60

# Cache Settings
CACHE_TTL_DRIVERS=300
CACHE_TTL_FARES=600
```

### Step 4.2: Create Project Files

You'll need to create all the project files from the implementation guide. Here are the key files to create:

**Key files to create:**
1. `main.py` - Main FastAPI application
2. `config/llm_config.py` - LLM configuration
3. `models/data_models.py` - Data models
4. `agents/passenger_agent.py` - Passenger agent
5. `agents/driver_agent.py` - Driver agent  
6. `agents/billing_agent.py` - Billing agent
7. `agents/dispatch_agent.py` - Dispatch agent
8. `gateway/ride_orchestrator.py` - Ride orchestrator
9. `services/` - All service files
10. `tests/` - Test files

**Quick setup script (create setup.py):**
```python
#!/usr/bin/env python3
import os
import subprocess
import sys

def create_file(filepath, content=""):
    """Create a file with optional content"""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w') as f:
        f.write(content)
    print(f"Created: {filepath}")

def setup_project():
    """Setup basic project structure"""
    files_to_create = [
        "main.py",
        "config/__init__.py",
        "config/llm_config.py", 
        "models/__init__.py",
        "models/data_models.py",
        "agents/__init__.py",
        "agents/passenger_agent.py",
        "agents/driver_agent.py", 
        "agents/billing_agent.py",
        "agents/dispatch_agent.py",
        "gateway/__init__.py",
        "gateway/ride_orchestrator.py",
        "services/__init__.py",
        "tests/__init__.py",
        "demo/demo_script.py",
        "README.md"
    ]
    
    for file_path in files_to_create:
        if not os.path.exists(file_path):
            create_file(file_path, f"# {file_path}\n# TODO: Implement this file\n")
    
    print("Basic project structure created!")
    print("Please copy the implementation code from the project guide.")

if __name__ == "__main__":
    setup_project()
```

**Run setup:**
```bash
python setup.py
```

---

## 5. Running the Application

### Step 5.1: Start Ollama Service

**Terminal 1 - Start Ollama:**
```bash
# Start Ollama server
ollama serve

# Keep this terminal open
# You should see: "Ollama server is running on http://localhost:11434"
```

### Step 5.2: Start the Application

**Terminal 2 - Start the App:**
```bash
# Make sure virtual environment is activated
source venv/bin/activate  # Linux/Mac
# or venv\Scripts\activate  # Windows

# Start the FastAPI application
python main.py

# Alternative: Use uvicorn directly
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

**Expected output:**
```
🚀 Starting Multi-Agent Ride Sharing System
🦙 Initializing local Llama agents...
✅ Ollama connection verified
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

### Step 5.3: Verify Setup

**Check system health:**
```bash
# Test health endpoint
curl http://localhost:8000/api/v1/health

# Expected response:
{
  "status": "healthy",
  "llm_status": "healthy", 
  "version": "1.0.0",
  "agents": ["passenger", "driver", "billing", "dispatch"]
}
```

---

## 6. Testing the Setup

### Step 6.1: Access API Documentation

Open your web browser and navigate to:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Step 6.2: Run the Demo Script

**Terminal 3 - Demo:**
```bash
# Navigate to project directory
cd ride-sharing-system

# Activate virtual environment
source venv/bin/activate  # Linux/Mac
# or venv\Scripts\activate  # Windows

# Run the demo
python demo/demo_script.py

# Or use the bash script (Linux/Mac only):
chmod +x demo/run_demo.sh
./demo/run_demo.sh
```

### Step 6.3: Manual API Testing

**Test driver registration:**
```bash
curl -X POST "http://localhost:8000/api/v1/drivers/register" \
     -H "Content-Type: application/json" \
     -d '{
       "name": "Test Driver",
       "vehicle": "Toyota Camry 2020",
       "license": "TEST123456789",
       "location": {"lat": 40.7128, "lng": -74.0060}
     }'
```

**Test ride request:**
```bash
curl -X POST "http://localhost:8000/api/v1/rides/request" \
     -H "Content-Type: application/json" \
     -d '{
       "passenger_id": "test_passenger_123",
       "pickup_location": {
         "lat": 40.7128,
         "lng": -74.0060,
         "address": "Manhattan, NYC"
       },
       "destination": {
         "lat": 40.7589,
         "lng": -73.9851,
         "address": "Times Square, NYC"
       }
     }'
```

### Step 6.4: Run Tests

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=. --cov-report=html

# Run specific test categories
pytest tests/test_integration.py -v
pytest tests/test_performance.py -v

# View coverage report
open htmlcov/index.html  # Mac
start htmlcov/index.html  # Windows
xdg-open htmlcov/index.html  # Linux
```

---

## 7. Docker Setup (Alternative)

If you prefer to run everything in containers:

### Step 7.1: Create Docker Files

**Dockerfile:**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create logs directory
RUN mkdir -p logs

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
  CMD curl -f http://localhost:8000/api/v1/health || exit 1

# Run the application
CMD ["python", "main.py"]
```

**docker-compose.yml:**
```yaml
version: '3.8'

services:
  # Ollama service for local LLM
  ollama:
    image: ollama/ollama:latest
    container_name: ride_sharing_ollama
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    environment:
      - OLLAMA_ORIGINS=*
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:11434/api/tags"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Redis for caching (optional)
  redis:
    image: redis:7-alpine
    container_name: ride_sharing_redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    restart: unless-stopped
    command: redis-server --appendonly yes
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Main application
  ride-sharing-app:
    build: .
    container_name: ride_sharing_app
    ports:
      - "8000:8000"
    depends_on:
      ollama:
        condition: service_healthy
      redis:
        condition: service_healthy
    environment:
      - OLLAMA_HOST=http://ollama:11434
      - REDIS_HOST=redis
      - REDIS_PORT=6379
      - API_HOST=0.0.0.0
      - API_PORT=8000
    volumes:
      - ./logs:/app/logs
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/v1/health"]
      interval: 30s
      timeout: 10s
      retries: 3

volumes:
  ollama_data:
    driver: local
  redis_data:
    driver: local
```

### Step 7.2: Run with Docker

```bash
# Build and start all services
docker-compose up --build

# Initialize Llama model in container
docker-compose exec ollama ollama pull llama3.3:70b-instruct

# View logs
docker-compose logs -f ride-sharing-app

# Stop services
docker-compose down
```

---

## 8. Troubleshooting

### 8.1 Common Issues and Solutions

#### Issue: "Ollama connection failed"
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# If not running, start Ollama
ollama serve

# Check firewall settings (Windows)
# Allow Python and Ollama through Windows Firewall

# Check if port is in use
netstat -an | grep 11434  # Linux/Mac
netstat -an | findstr 11434  # Windows
```

#### Issue: "Model not found" or slow responses
```bash
# List available models
ollama list

# Download smaller model if having memory issues
ollama pull llama3.3:8b-instruct

# Update config to use smaller model
# Edit config/llm_config.py and change model name

# Check system resources
free -h  # Linux
top  # Linux/Mac
# Task Manager on Windows
```

#### Issue: "Permission denied" or "Module not found"
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt

# Check Python path
python -c "import sys; print(sys.path)"

# Fix permissions (Linux/Mac)
chmod +x demo/run_demo.sh
sudo chown -R $USER:$USER .
```

#### Issue: "Port already in use"
```bash
# Find what's using port 8000
lsof -i :8000  # Linux/Mac
netstat -ano | findstr :8000  # Windows

# Kill process using the port
kill -9 <PID>  # Linux/Mac
taskkill /PID <PID> /F  # Windows

# Use different port
python main.py --port 8001
```

#### Issue: Tests failing

```bash
# Install test dependencies
pip install pytest pytest-asyncio pytest-cov

# Run tests with verbose output
pytest -v -s

# Check if Ollama is running during tests
ollama serve

# Skip slow tests
pytest -m "not slow"
```

### 8.3 Platform-Specific Issues

#### Windows:
```bash
# If having path issues, use full paths:
C:\Python311\python.exe -m venv venv
venv\Scripts\python.exe main.py

# PowerShell execution policy:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### macOS:
```bash
# If homebrew installation issues:
brew doctor
brew cleanup

# Certificate issues:
pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org -r requirements.txt
```

#### Linux:
```bash
# If missing system libraries:
sudo apt install build-essential python3-dev

# Permission issues:
sudo usermod -aG docker $USER
newgrp docker
```

---

## 🎉 Congratulations!

If you've followed this guide, you should now have:
- ✅ A fully functional Multi-Agent Ride Sharing System
- ✅ Local LLM integration with Llama 3.3
- ✅ Complete REST API with documentation
- ✅ Working demo and test suite
- ✅ Production-ready deployment options

### Next Steps:
1. **Explore the API**: Visit http://localhost:8000/docs
2. **Run the Demo**: Execute the demo script to see all features
3. **Run Tests**: Validate everything works with pytest
4. **Customize**: Modify agents and add your own features
5. **Deploy**: Use Docker for production deployment

### Resources:
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/api/v1/health
- **Metrics**: http://localhost:8000/api/v1/metrics
- **Logs**: Check `logs/app.log` for detailed logging

**Need Help?** Check the troubleshooting section or refer to the project documentation.

---

**Happy Coding! 🚀**