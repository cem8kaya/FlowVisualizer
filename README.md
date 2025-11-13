# Telecom Callflow Visualizer

A comprehensive tool for visualizing protocol, messaging, and packet flows in mobile telecom network sessions. Supports VoLTE, 3GPP Data, DIAMETER, and HTTP/2 protocols.

![Telecom Callflow Visualizer](https://img.shields.io/badge/telecom-visualizer-blue)
![Python](https://img.shields.io/badge/python-3.8+-green)
![Flask](https://img.shields.io/badge/flask-3.0-lightgrey)

## Features

### Supported Protocols

- **SIP (Session Initiation Protocol)** - VoLTE call signaling
- **RTP (Real-time Transport Protocol)** - Media streams
- **GTP (GPRS Tunneling Protocol)** - Bearer management (3GPP)
- **DIAMETER** - AAA (Authentication, Authorization, Accounting) signaling
- **HTTP/2** - Modern transport protocol for telecom applications

### Core Capabilities

- **PCAP File Upload & Processing** - Upload and analyze packet capture files
- **Interactive Callflow Visualization** - D3.js-powered sequence diagrams
- **Session Breakdown** - Automatic identification and parsing of telecom sessions
- **Packet Detail Drill-down** - Deep inspection of individual packets and protocol messages
- **Asynchronous Processing** - Handle large PCAP files without blocking the UI
- **Protocol Filtering** - Toggle visibility of different protocol types
- **Multi-session Support** - Analyze multiple concurrent sessions

## Architecture

```
FlowVisualizer/
├── app/
│   ├── __init__.py              # Flask application factory
│   ├── routes.py                # Web routes and API endpoints
│   ├── parsers/                 # Protocol parsers
│   │   ├── pcap_parser.py       # Main PCAP parser using PyShark
│   │   └── ...
│   ├── visualizers/             # Visualization generators
│   │   └── callflow_generator.py
│   ├── static/                  # Frontend assets
│   │   ├── css/styles.css
│   │   └── js/visualizer.js     # D3.js visualization logic
│   └── templates/               # HTML templates
│       ├── base.html
│       ├── index.html
│       └── callflow.html
├── uploads/                     # Uploaded PCAP files
├── config.py                    # Application configuration
├── requirements.txt             # Python dependencies
└── run.py                       # Application entry point
```

## Installation

### Prerequisites

- **Python 3.8+**
- **TShark** (Wireshark command-line tool)
- **Redis** (optional, for Celery-based async processing)

### Install TShark

#### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install tshark
```

#### macOS
```bash
brew install wireshark
```

#### CentOS/RHEL
```bash
sudo yum install wireshark
```

### Install Python Dependencies

```bash
# Clone the repository
git clone <repository-url>
cd FlowVisualizer

# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Verify TShark Installation

```bash
tshark --version
```

You should see output showing the TShark version.

## Configuration

Edit `config.py` to customize settings:

```python
# Maximum file upload size (default: 500MB)
MAX_CONTENT_LENGTH = 500 * 1024 * 1024

# Maximum packets to process (performance limit)
MAX_PACKETS_TO_PROCESS = 100000

# Processing timeout (seconds)
PACKET_PROCESSING_TIMEOUT = 300

# Allowed file extensions
ALLOWED_EXTENSIONS = {'pcap', 'pcapng', 'cap'}
```

## Usage

### Start the Application

```bash
python run.py
```

The application will be available at `http://localhost:5000`

### Upload and Analyze PCAP Files

1. **Navigate to the home page** - `http://localhost:5000`
2. **Upload a PCAP file** - Click "Upload and Analyze"
3. **Wait for processing** - Progress bar shows analysis status
4. **View callflow** - Interactive visualization displays protocol flows

### Visualization Features

- **Zoom & Pan** - Use mouse wheel to zoom, drag to pan
- **Protocol Filters** - Toggle protocol visibility in the sidebar
- **Packet Details** - Click on any message to see detailed packet information
- **Session Info** - View session summaries and statistics
- **Reset Zoom** - Click "Reset Zoom" to return to default view

## Protocol Parsing Details

### SIP (Session Initiation Protocol)

Extracts:
- SIP methods (INVITE, ACK, BYE, CANCEL, etc.)
- Response codes (100 Trying, 180 Ringing, 200 OK, etc.)
- Call-ID for session correlation
- From/To headers
- CSeq for message ordering

### RTP (Real-time Transport Protocol)

Extracts:
- SSRC (Synchronization Source)
- Payload type
- Sequence numbers
- Timestamps
- Aggregates RTP packets into media streams

### GTP (GPRS Tunneling Protocol)

Extracts:
- Message types (Create Bearer Request/Response, etc.)
- TEID (Tunnel Endpoint Identifier)
- GTP version
- Bearer management events

### DIAMETER

Extracts:
- Command codes
- Application IDs
- Session IDs
- Request/Answer flags
- AVPs (Attribute-Value Pairs)

### HTTP/2

Extracts:
- Stream IDs
- Frame types (HEADERS, DATA, SETTINGS, etc.)
- Frame lengths
- Headers (when present)

## Performance Considerations

- **Large PCAP Files**: Processing is done asynchronously to prevent UI blocking
- **Packet Limit**: Default limit of 100,000 packets (configurable in `config.py`)
- **Memory Usage**: PyShark uses `keep_packets=False` to minimize memory consumption
- **Filtering**: Apply protocol filters to reduce visualization complexity

## Development

### Running in Development Mode

```bash
export FLASK_ENV=development
python run.py
```

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run tests
pytest tests/
```

### Adding New Protocol Support

1. Create a parser method in `app/parsers/pcap_parser.py`:
   ```python
   def _parse_new_protocol(self, packet, packet_info: Dict):
       # Extract protocol-specific information
       pass
   ```

2. Add flow generation in `app/visualizers/callflow_generator.py`:
   ```python
   def _generate_new_protocol_flows(self):
       # Generate visualization data
       pass
   ```

3. Update protocol colors and filters in the frontend

## Deployment

### Production Deployment with Gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:8000 run:app
```

### Using Docker (Optional)

Create a `Dockerfile`:

```dockerfile
FROM python:3.9-slim

RUN apt-get update && apt-get install -y tshark

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "run:app"]
```

Build and run:

```bash
docker build -t callflow-visualizer .
docker run -p 5000:5000 callflow-visualizer
```

## Troubleshooting

### TShark Permission Issues

If you encounter permission errors with TShark:

```bash
# Add user to wireshark group
sudo usermod -a -G wireshark $USER

# Reconfigure TShark permissions
sudo dpkg-reconfigure wireshark-common
```

### PyShark Import Errors

Ensure TShark is in your PATH:

```bash
export PATH=$PATH:/usr/bin/tshark
```

### Large File Upload Failures

Increase the upload size limit in `config.py` and your web server configuration.

## Future Enhancements

- [ ] Real-time traffic capture via interface mirroring
- [ ] Agent-based data collection support
- [ ] Advanced analytics and KPI calculations
- [ ] Export callflow diagrams (PNG, SVG, PDF)
- [ ] Database integration for session history
- [ ] User authentication and multi-tenancy
- [ ] Comparative analysis of multiple captures
- [ ] Machine learning-based anomaly detection

## Technology Stack

- **Backend**: Python, Flask
- **Packet Analysis**: TShark, PyShark
- **Frontend**: HTML5, CSS3, JavaScript
- **Visualization**: D3.js
- **UI Framework**: Bootstrap 5
- **Icons**: Font Awesome
- **Async Processing**: Threading (Celery optional)

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

See the [LICENSE](LICENSE) file for details.

## Support

For issues and questions:
- Create an issue in the GitHub repository
- Check existing documentation
- Review TShark documentation for protocol-specific queries

## Acknowledgments

- **Wireshark/TShark** - Powerful packet analysis
- **PyShark** - Python wrapper for TShark
- **D3.js** - Interactive visualizations
- **Flask** - Web framework
- **Bootstrap** - UI framework

---

**Built for telecom engineers, network analysts, and protocol developers**
