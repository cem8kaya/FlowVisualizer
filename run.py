#!/usr/bin/env python3
"""
Telecom Callflow Visualizer - Main Entry Point
"""

from app import create_app
import os

app = create_app()

if __name__ == '__main__':
    # Development server
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV', 'development') == 'development'

    print(f"""
    ╔════════════════════════════════════════════════════╗
    ║   Telecom Callflow Visualizer                      ║
    ║   VoLTE / 3GPP / DIAMETER / HTTP/2 Flow Analysis   ║
    ╚════════════════════════════════════════════════════╝

    Server running at: http://localhost:{port}
    Press CTRL+C to quit
    """)

    app.run(host='0.0.0.0', port=port, debug=debug)
