# Dockerfile for Telecom Callflow Visualizer

FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Install system dependencies including TShark
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    tshark \
    wireshark-common \
    && rm -rf /var/lib/apt/lists/*

# Configure TShark to run as non-root
RUN groupadd -r wireshark && \
    usermod -a -G wireshark root && \
    chgrp wireshark /usr/bin/dumpcap && \
    chmod 750 /usr/bin/dumpcap && \
    setcap 'CAP_NET_RAW+eip CAP_NET_ADMIN+eip' /usr/bin/dumpcap

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create uploads directory
RUN mkdir -p uploads && chmod 777 uploads

# Expose port
EXPOSE 5000

# Set environment variables
ENV FLASK_APP=run.py
ENV PYTHONUNBUFFERED=1

# Run the application
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "--timeout", "300", "run:app"]
