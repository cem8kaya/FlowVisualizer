# Installation Guide

## Quick Start

### Automated Setup (Linux/macOS)

```bash
chmod +x setup.sh
./setup.sh
```

Then:

```bash
source venv/bin/activate
python run.py
```

### Manual Setup

#### 1. Install TShark

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install tshark
```

**macOS:**
```bash
brew install wireshark
```

**CentOS/RHEL:**
```bash
sudo yum install wireshark
```

**Windows:**
Download and install Wireshark from: https://www.wireshark.org/download.html

#### 2. Install Python Dependencies

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # Linux/macOS
# OR
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

#### 3. Configure TShark Permissions (Linux)

```bash
# Add user to wireshark group
sudo usermod -a -G wireshark $USER

# Reconfigure wireshark-common
sudo dpkg-reconfigure wireshark-common
# Select "Yes" when prompted

# Log out and log back in for group changes to take effect
```

#### 4. Verify Installation

```bash
# Check TShark
tshark --version

# Check Python packages
pip list | grep pyshark
```

## Docker Installation

### Using Docker Compose (Recommended)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

Access the application at: http://localhost:5000

### Using Docker Only

```bash
# Build image
docker build -t callflow-visualizer .

# Run container
docker run -p 5000:5000 -v $(pwd)/uploads:/app/uploads callflow-visualizer
```

## Environment Variables

Create a `.env` file in the project root:

```bash
# Flask settings
SECRET_KEY=your-secret-key-here
FLASK_ENV=production

# Upload settings
MAX_CONTENT_LENGTH=524288000  # 500MB in bytes

# Celery settings (optional)
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

## Troubleshooting

### TShark Permission Denied

**Problem:** `Permission denied` error when running TShark

**Solution:**
```bash
sudo chmod +x /usr/bin/dumpcap
sudo setcap 'CAP_NET_RAW+eip CAP_NET_ADMIN+eip' /usr/bin/dumpcap
```

### PyShark Not Finding TShark

**Problem:** `TShark not found` error

**Solution:**
```bash
# Find TShark path
which tshark

# Set environment variable
export TSHARK_PATH=/usr/bin/tshark

# Or add to .bashrc / .zshrc
echo 'export TSHARK_PATH=/usr/bin/tshark' >> ~/.bashrc
```

### Large File Upload Fails

**Problem:** Upload fails for files > 100MB

**Solution:** Increase limits in `config.py`:
```python
MAX_CONTENT_LENGTH = 1000 * 1024 * 1024  # 1GB
```

And in your reverse proxy (nginx example):
```nginx
client_max_body_size 1000M;
```

### Out of Memory When Processing Large Files

**Problem:** Process crashes with large PCAP files

**Solution:** Reduce packet limit in `config.py`:
```python
MAX_PACKETS_TO_PROCESS = 50000  # Reduce from 100000
```

## Production Deployment

### Using Gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:8000 --timeout 300 run:app
```

### Using systemd (Linux)

Create `/etc/systemd/system/callflow-visualizer.service`:

```ini
[Unit]
Description=Callflow Visualizer
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/opt/callflow-visualizer
Environment="PATH=/opt/callflow-visualizer/venv/bin"
ExecStart=/opt/callflow-visualizer/venv/bin/gunicorn -w 4 -b 0.0.0.0:8000 run:app

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable callflow-visualizer
sudo systemctl start callflow-visualizer
```

### Behind Nginx

Example nginx configuration:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    client_max_body_size 500M;

    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_read_timeout 300s;
    }
}
```

## Testing the Installation

### Sample Test

```bash
# Activate virtual environment
source venv/bin/activate

# Run the application
python run.py

# In another terminal, test the endpoint
curl http://localhost:5000/
```

### Getting Test PCAP Files

**Option 1:** Use Wireshark sample captures
- Visit: https://wiki.wireshark.org/SampleCaptures
- Download SIP/RTP samples

**Option 2:** Capture your own
```bash
# Capture SIP traffic (requires root)
sudo tshark -i any -f "port 5060" -w sip_capture.pcap

# Stop with Ctrl+C after capturing some packets
```

**Option 3:** Generate test traffic
- Use SIPp tool: http://sipp.sourceforge.net/
- Generate VoLTE test calls

## Updating

```bash
# Pull latest code
git pull

# Activate virtual environment
source venv/bin/activate

# Update dependencies
pip install -r requirements.txt --upgrade

# Restart application
```

## Uninstall

```bash
# Remove virtual environment
rm -rf venv/

# Remove uploaded files
rm -rf uploads/*

# Remove database (if using)
rm -f *.db

# Uninstall system packages (optional)
sudo apt-get remove tshark  # Ubuntu/Debian
brew uninstall wireshark    # macOS
```
