import os

class Config:
    """Application configuration."""

    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'

    # Upload settings
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
    MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 500MB max file size
    ALLOWED_EXTENSIONS = {'pcap', 'pcapng', 'cap'}

    # Packet processing settings
    MAX_PACKETS_TO_PROCESS = 100000  # Limit for performance
    PACKET_PROCESSING_TIMEOUT = 300  # 5 minutes timeout

    # Celery settings (for async processing)
    CELERY_BROKER_URL = os.environ.get('CELERY_BROKER_URL') or 'redis://localhost:6379/0'
    CELERY_RESULT_BACKEND = os.environ.get('CELERY_RESULT_BACKEND') or 'redis://localhost:6379/0'

    # Database settings (optional)
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///flowvisualizer.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Protocol settings
    PROTOCOLS_TO_PARSE = ['sip', 'rtp', 'gtp', 'diameter', 'http2']

    # TShark settings
    TSHARK_PATH = os.environ.get('TSHARK_PATH') or 'tshark'  # Assumes tshark is in PATH
