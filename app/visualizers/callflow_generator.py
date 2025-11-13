"""Generate callflow visualization data from parsed sessions."""

from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)


class CallflowGenerator:
    """Generate callflow visualization data from parsed packet sessions."""

    def __init__(self, sessions_data: Dict[str, Any]):
        """
        Initialize callflow generator.

        Args:
            sessions_data: Parsed session data from PCAPParser
        """
        self.sessions_data = sessions_data
        self.flows = []
        self.participants = set()

    def generate(self) -> Dict[str, Any]:
        """
        Generate visualization data for callflows.

        Returns:
            Dictionary containing callflow visualization data
        """
        logger.info("Generating callflow visualization data")

        # Generate flows for each session type
        self._generate_sip_flows()
        self._generate_rtp_flows()
        self._generate_gtp_flows()
        self._generate_diameter_flows()
        self._generate_http2_flows()

        # Sort flows by timestamp
        self.flows.sort(key=lambda x: x['timestamp'])

        return {
            'summary': self.sessions_data.get('summary', {}),
            'participants': list(self.participants),
            'flows': self.flows,
            'sessions': self._get_session_summaries()
        }

    def _generate_sip_flows(self):
        """Generate SIP callflow messages."""
        sessions = self.sessions_data.get('sessions', {})

        for session_key, session_data in sessions.items():
            if not session_key.startswith('SIP_'):
                continue

            for packet in session_data.get('packets', []):
                if 'sip' not in packet:
                    continue

                sip = packet['sip']
                src = packet.get('src_ip', 'Unknown')
                dst = packet.get('dst_ip', 'Unknown')

                self.participants.add(src)
                self.participants.add(dst)

                # Determine message description
                if sip.get('type') == 'request':
                    message = sip.get('method', 'UNKNOWN')
                    description = f"SIP {message}"
                else:
                    status = sip.get('status_code', 'UNKNOWN')
                    message = f"{status}"
                    description = f"SIP {status}"

                flow = {
                    'id': f"sip_{packet['number']}",
                    'type': 'SIP',
                    'timestamp': packet['timestamp'],
                    'packet_num': packet['number'],
                    'source': src,
                    'destination': dst,
                    'message': message,
                    'description': description,
                    'details': sip,
                    'session_id': session_key
                }

                self.flows.append(flow)

    def _generate_rtp_flows(self):
        """Generate RTP media flow representations."""
        sessions = self.sessions_data.get('sessions', {})

        # RTP flows are typically numerous, so we create aggregated representations
        for session_key, session_data in sessions.items():
            if not session_key.startswith('RTP_'):
                continue

            packets = session_data.get('packets', [])
            if not packets:
                continue

            # Create a single flow entry representing the RTP stream
            first_packet = packets[0]
            last_packet = packets[-1]

            if 'rtp' in first_packet:
                rtp = first_packet['rtp']
                src = first_packet.get('src_ip', 'Unknown')
                dst = first_packet.get('dst_ip', 'Unknown')

                self.participants.add(src)
                self.participants.add(dst)

                flow = {
                    'id': session_key,
                    'type': 'RTP',
                    'timestamp': first_packet['timestamp'],
                    'packet_num': first_packet['number'],
                    'source': src,
                    'destination': dst,
                    'message': 'Media Stream',
                    'description': f"RTP Stream (SSRC: {rtp.get('ssrc', 'N/A')}, {len(packets)} packets)",
                    'details': {
                        'ssrc': rtp.get('ssrc'),
                        'payload_type': rtp.get('payload_type'),
                        'packet_count': len(packets),
                        'start_time': first_packet['timestamp'],
                        'end_time': last_packet['timestamp']
                    },
                    'session_id': session_key
                }

                self.flows.append(flow)

    def _generate_gtp_flows(self):
        """Generate GTP bearer management flows."""
        sessions = self.sessions_data.get('sessions', {})

        for session_key, session_data in sessions.items():
            if not session_key.startswith('GTP_'):
                continue

            for packet in session_data.get('packets', []):
                if 'gtp' not in packet:
                    continue

                gtp = packet['gtp']
                src = packet.get('src_ip', 'Unknown')
                dst = packet.get('dst_ip', 'Unknown')

                self.participants.add(src)
                self.participants.add(dst)

                message_type = gtp.get('message_type', 'UNKNOWN')
                description = f"GTP {message_type}"

                flow = {
                    'id': f"gtp_{packet['number']}",
                    'type': 'GTP',
                    'timestamp': packet['timestamp'],
                    'packet_num': packet['number'],
                    'source': src,
                    'destination': dst,
                    'message': message_type,
                    'description': description,
                    'details': gtp,
                    'session_id': session_key
                }

                self.flows.append(flow)

    def _generate_diameter_flows(self):
        """Generate DIAMETER AAA flows."""
        sessions = self.sessions_data.get('sessions', {})

        for session_key, session_data in sessions.items():
            if not session_key.startswith('DIAMETER_'):
                continue

            for packet in session_data.get('packets', []):
                if 'diameter' not in packet:
                    continue

                diameter = packet['diameter']
                src = packet.get('src_ip', 'Unknown')
                dst = packet.get('dst_ip', 'Unknown')

                self.participants.add(src)
                self.participants.add(dst)

                cmd_code = diameter.get('command_code', 'UNKNOWN')
                is_request = diameter.get('is_request', True)
                msg_type = 'Request' if is_request else 'Answer'

                description = f"DIAMETER {cmd_code} {msg_type}"

                flow = {
                    'id': f"diameter_{packet['number']}",
                    'type': 'DIAMETER',
                    'timestamp': packet['timestamp'],
                    'packet_num': packet['number'],
                    'source': src,
                    'destination': dst,
                    'message': f"{cmd_code} {msg_type}",
                    'description': description,
                    'details': diameter,
                    'session_id': session_key
                }

                self.flows.append(flow)

    def _generate_http2_flows(self):
        """Generate HTTP/2 stream flows."""
        sessions = self.sessions_data.get('sessions', {})

        for session_key, session_data in sessions.items():
            if not session_key.startswith('HTTP2_'):
                continue

            for packet in session_data.get('packets', []):
                if 'http2' not in packet:
                    continue

                http2 = packet['http2']
                src = packet.get('src_ip', 'Unknown')
                dst = packet.get('dst_ip', 'Unknown')

                self.participants.add(src)
                self.participants.add(dst)

                frame_type = http2.get('frame_type', 'UNKNOWN')
                stream_id = http2.get('stream_id', 'N/A')

                description = f"HTTP/2 {frame_type} (Stream {stream_id})"

                flow = {
                    'id': f"http2_{packet['number']}",
                    'type': 'HTTP2',
                    'timestamp': packet['timestamp'],
                    'packet_num': packet['number'],
                    'source': src,
                    'destination': dst,
                    'message': frame_type,
                    'description': description,
                    'details': http2,
                    'session_id': session_key
                }

                self.flows.append(flow)

    def _get_session_summaries(self) -> List[Dict[str, Any]]:
        """Get summary information for each session."""
        summaries = []
        sessions = self.sessions_data.get('sessions', {})

        for session_key, session_data in sessions.items():
            protocol = session_key.split('_')[0]
            packets = session_data.get('packets', [])

            if not packets:
                continue

            summary = {
                'session_id': session_key,
                'protocol': protocol,
                'packet_count': len(packets),
                'start_time': session_data.get('start_time', 0),
                'end_time': session_data.get('end_time', 0),
                'duration': session_data.get('end_time', 0) - session_data.get('start_time', 0)
            }

            # Add protocol-specific summary info
            if protocol == 'SIP' and packets[0].get('sip'):
                summary['call_id'] = packets[0]['sip'].get('call_id')
            elif protocol == 'RTP' and packets[0].get('rtp'):
                summary['ssrc'] = packets[0]['rtp'].get('ssrc')
            elif protocol == 'GTP' and packets[0].get('gtp'):
                summary['teid'] = packets[0]['gtp'].get('teid')
            elif protocol == 'DIAMETER' and packets[0].get('diameter'):
                summary['session_id_diameter'] = packets[0]['diameter'].get('session_id')
            elif protocol == 'HTTP2' and packets[0].get('http2'):
                summary['stream_id'] = packets[0]['http2'].get('stream_id')

            summaries.append(summary)

        return summaries
