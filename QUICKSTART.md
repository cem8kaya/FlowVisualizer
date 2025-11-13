# Quick Start Guide

Get started with the Telecom Callflow Visualizer in 5 minutes!

## Prerequisites

- Python 3.8 or higher
- TShark (Wireshark CLI)

## Installation

### Option 1: Automated Setup (Linux/macOS)

```bash
# Clone the repository
git clone <repository-url>
cd FlowVisualizer

# Run setup script
chmod +x setup.sh
./setup.sh

# Activate virtual environment
source venv/bin/activate
```

### Option 2: Manual Setup

```bash
# Install TShark
# Ubuntu/Debian:
sudo apt-get install tshark

# macOS:
brew install wireshark

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Option 3: Docker

```bash
# Using Docker Compose
docker-compose up -d

# Access at http://localhost:5000
```

## Running the Application

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Start the server
python run.py
```

Open your browser and navigate to: **http://localhost:5000**

## Using the Visualizer

### Step 1: Upload PCAP File

1. Click on the file upload button on the home page
2. Select a `.pcap`, `.pcapng`, or `.cap` file
3. Click "Upload and Analyze"

**Don't have a PCAP file?** Download sample captures from:
- https://wiki.wireshark.org/SampleCaptures
- Look for SIP, VoLTE, or telecom-related captures

### Step 2: Wait for Processing

- Progress bar shows upload and processing status
- Processing time depends on file size
- Typical processing: ~5-30 seconds for small files

### Step 3: View Callflow

Once processing completes, you'll see:

- **Interactive sequence diagram** showing protocol flows
- **Participant lifelines** representing network entities
- **Message flows** with arrows indicating direction
- **Timeline** on the left showing packet timestamps

### Step 4: Explore the Visualization

**Filter Protocols:**
- Use checkboxes in the sidebar to show/hide protocols
- Toggle SIP, RTP, GTP, DIAMETER, HTTP/2

**Zoom & Pan:**
- Mouse wheel to zoom in/out
- Click and drag to pan
- Click "Reset Zoom" to return to default view

**View Packet Details:**
- Click on any message arrow
- See detailed packet information
- View protocol-specific fields

**Session Information:**
- View session summaries in the sidebar
- See packet counts and durations
- Browse detected sessions by protocol

## Example Workflows

### Analyzing a VoLTE Call

1. Upload PCAP with VoLTE traffic
2. Look for SIP INVITE message (call setup)
3. Follow SIP signaling sequence
4. Identify RTP media streams
5. Click on packets to see details

### Debugging Bearer Setup Issues

1. Upload PCAP with GTP traffic
2. Filter to show only GTP protocol
3. Look for Create Bearer messages
4. Check request/response pairs
5. Verify bearer establishment

### Examining DIAMETER AAA Flows

1. Upload PCAP with DIAMETER traffic
2. Filter to show DIAMETER only
3. Identify authentication requests
4. Follow session establishment
5. Check AVP values in packet details

## Tips & Tricks

### Performance

- For large files (>100MB), processing may take several minutes
- Default limit: 100,000 packets (configurable in `config.py`)
- Reduce packet limit if experiencing slowness

### File Preparation

**Best practices for PCAP files:**
- Filter capture to relevant protocols during capture
- Use display filters in Wireshark before saving
- Keep files under 500MB for best performance

**Wireshark pre-filtering:**
```bash
tshark -r large_capture.pcap -Y "sip or rtp or gtp" -w filtered.pcap
```

### Multiple Sessions

- The tool automatically detects multiple sessions
- Each session is grouped by Call-ID, SSRC, TEID, etc.
- View session list in sidebar

### Keyboard Shortcuts

- **Zoom In**: Mouse wheel up
- **Zoom Out**: Mouse wheel down
- **Pan**: Click and drag

## Troubleshooting

### "TShark not found" Error

```bash
# Verify TShark installation
tshark --version

# If not found, install:
sudo apt-get install tshark  # Ubuntu
brew install wireshark       # macOS
```

### Upload Fails

- Check file size (default max: 500MB)
- Verify file format (.pcap, .pcapng, .cap)
- Check browser console for errors

### No Flows Displayed

- Ensure PCAP contains supported protocols
- Check protocol filters are enabled
- Verify file is not corrupted

### Processing Timeout

- Reduce `MAX_PACKETS_TO_PROCESS` in `config.py`
- Split large PCAP into smaller files
- Increase timeout in `config.py`

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [INSTALL.md](INSTALL.md) for deployment options
- Explore protocol-specific features
- Try different PCAP files

## Getting Sample PCAP Files

### Wireshark Sample Captures

Visit: https://wiki.wireshark.org/SampleCaptures

Recommended samples:
- `SIP_CALL_RTP_G711.pcap` - SIP call with RTP
- `diameter.pcap` - DIAMETER protocol
- `gtp_example.pcap` - GTP tunneling

### Generate Your Own

Using SIPp (SIP test tool):
```bash
# Install SIPp
sudo apt-get install sipp

# Run a test call while capturing
tshark -i any -f "port 5060" -w my_sip_capture.pcap &
sipp -sn uac localhost
```

## Support

- **Documentation**: See README.md
- **Issues**: Check existing issues or create new one
- **TShark Docs**: https://www.wireshark.org/docs/man-pages/tshark.html

## What's Next?

Once you're comfortable with basic usage:

1. Explore advanced filtering options
2. Analyze real production captures
3. Compare multiple captures
4. Customize protocol colors and display
5. Export findings and reports

---

**Ready to visualize your telecom traffic!** 🚀
