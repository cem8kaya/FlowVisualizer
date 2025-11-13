"""Main PCAP parser that coordinates protocol-specific parsers."""

import pyshark
from typing import List, Dict, Any
from collections import defaultdict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PCAPParser:
    """Main parser for PCAP files supporting multiple telecom protocols."""

    def __init__(self, filepath: str, max_packets: int = 100000):
        """
        Initialize PCAP parser.

        Args:
            filepath: Path to PCAP file
            max_packets: Maximum number of packets to process
        """
        self.filepath = filepath
        self.max_packets = max_packets
        self.sessions = defaultdict(list)
        self.packets = []

    def parse(self) -> Dict[str, Any]:
        """
        Parse PCAP file and extract protocol flows.

        Returns:
            Dictionary containing parsed sessions and flow data
        """
        logger.info(f"Starting to parse PCAP file: {self.filepath}")

        try:
            # Open PCAP file with PyShark
            cap = pyshark.FileCapture(
                self.filepath,
                keep_packets=False,  # Don't keep all packets in memory
                use_json=True,
                include_raw=True
            )

            packet_count = 0
            for packet in cap:
                if packet_count >= self.max_packets:
                    logger.warning(f"Reached max packet limit: {self.max_packets}")
                    break

                try:
                    self._process_packet(packet, packet_count)
                    packet_count += 1

                    if packet_count % 1000 == 0:
                        logger.info(f"Processed {packet_count} packets...")

                except Exception as e:
                    logger.error(f"Error processing packet {packet_count}: {e}")
                    continue

            cap.close()
            logger.info(f"Completed parsing {packet_count} packets")

            # Post-process and organize sessions
            return self._organize_sessions()

        except Exception as e:
            logger.error(f"Error parsing PCAP file: {e}")
            raise

    def _process_packet(self, packet, packet_num: int):
        """Process individual packet and extract relevant protocol information."""
        packet_info = {
            'number': packet_num,
            'timestamp': float(packet.sniff_timestamp) if hasattr(packet, 'sniff_timestamp') else 0,
            'length': int(packet.length) if hasattr(packet, 'length') else 0,
            'protocols': []
        }

        # Extract layer information
        if hasattr(packet, 'layers'):
            for layer in packet.layers:
                layer_name = layer.layer_name.upper()
                packet_info['protocols'].append(layer_name)

        # Extract IP information
        if hasattr(packet, 'ip'):
            packet_info['src_ip'] = packet.ip.src if hasattr(packet.ip, 'src') else None
            packet_info['dst_ip'] = packet.ip.dst if hasattr(packet.ip, 'dst') else None

        # Process SIP packets
        if hasattr(packet, 'sip'):
            self._parse_sip(packet, packet_info)

        # Process RTP packets
        if hasattr(packet, 'rtp'):
            self._parse_rtp(packet, packet_info)

        # Process GTP packets
        if hasattr(packet, 'gtp'):
            self._parse_gtp(packet, packet_info)

        # Process DIAMETER packets
        if hasattr(packet, 'diameter'):
            self._parse_diameter(packet, packet_info)

        # Process HTTP/2 packets
        if hasattr(packet, 'http2'):
            self._parse_http2(packet, packet_info)

        self.packets.append(packet_info)

    def _parse_sip(self, packet, packet_info: Dict):
        """Parse SIP protocol information."""
        sip_data = {}

        try:
            if hasattr(packet.sip, 'method'):
                sip_data['method'] = packet.sip.method
                sip_data['type'] = 'request'
            elif hasattr(packet.sip, 'status_code'):
                sip_data['status_code'] = packet.sip.status_code
                sip_data['type'] = 'response'

            if hasattr(packet.sip, 'call_id'):
                sip_data['call_id'] = packet.sip.call_id

            if hasattr(packet.sip, 'from'):
                sip_data['from'] = packet.sip.get_field_value('from')

            if hasattr(packet.sip, 'to'):
                sip_data['to'] = packet.sip.get_field_value('to')

            if hasattr(packet.sip, 'cseq'):
                sip_data['cseq'] = packet.sip.cseq

            packet_info['sip'] = sip_data

            # Add to SIP sessions
            if 'call_id' in sip_data:
                self.sessions[f"SIP_{sip_data['call_id']}"].append(packet_info)

        except Exception as e:
            logger.debug(f"Error parsing SIP packet: {e}")

    def _parse_rtp(self, packet, packet_info: Dict):
        """Parse RTP protocol information."""
        rtp_data = {}

        try:
            if hasattr(packet.rtp, 'ssrc'):
                rtp_data['ssrc'] = packet.rtp.ssrc

            if hasattr(packet.rtp, 'p_type'):
                rtp_data['payload_type'] = packet.rtp.p_type

            if hasattr(packet.rtp, 'seq'):
                rtp_data['sequence'] = packet.rtp.seq

            if hasattr(packet.rtp, 'timestamp'):
                rtp_data['rtp_timestamp'] = packet.rtp.timestamp

            packet_info['rtp'] = rtp_data

            # Group by SSRC
            if 'ssrc' in rtp_data:
                self.sessions[f"RTP_{rtp_data['ssrc']}"].append(packet_info)

        except Exception as e:
            logger.debug(f"Error parsing RTP packet: {e}")

    def _parse_gtp(self, packet, packet_info: Dict):
        """Parse GTP protocol information."""
        gtp_data = {}

        try:
            if hasattr(packet.gtp, 'message_type'):
                gtp_data['message_type'] = packet.gtp.message_type

            if hasattr(packet.gtp, 'teid'):
                gtp_data['teid'] = packet.gtp.teid

            if hasattr(packet.gtp, 'version'):
                gtp_data['version'] = packet.gtp.version

            packet_info['gtp'] = gtp_data

            # Group by TEID
            if 'teid' in gtp_data:
                self.sessions[f"GTP_{gtp_data['teid']}"].append(packet_info)

        except Exception as e:
            logger.debug(f"Error parsing GTP packet: {e}")

    def _parse_diameter(self, packet, packet_info: Dict):
        """Parse DIAMETER protocol information."""
        diameter_data = {}

        try:
            if hasattr(packet.diameter, 'cmd_code'):
                diameter_data['command_code'] = packet.diameter.cmd_code

            if hasattr(packet.diameter, 'application_id'):
                diameter_data['application_id'] = packet.diameter.application_id

            if hasattr(packet.diameter, 'session_id'):
                diameter_data['session_id'] = packet.diameter.session_id

            if hasattr(packet.diameter, 'flags_request'):
                diameter_data['is_request'] = packet.diameter.flags_request == '1'

            # Extract AVPs (Attribute-Value Pairs)
            avps = []
            # Note: This is simplified - real implementation would iterate through all AVPs
            diameter_data['avps'] = avps

            packet_info['diameter'] = diameter_data

            # Group by session ID
            if 'session_id' in diameter_data:
                self.sessions[f"DIAMETER_{diameter_data['session_id']}"].append(packet_info)

        except Exception as e:
            logger.debug(f"Error parsing DIAMETER packet: {e}")

    def _parse_http2(self, packet, packet_info: Dict):
        """Parse HTTP/2 protocol information."""
        http2_data = {}

        try:
            if hasattr(packet.http2, 'stream_id'):
                http2_data['stream_id'] = packet.http2.stream_id

            if hasattr(packet.http2, 'type'):
                http2_data['frame_type'] = packet.http2.type

            if hasattr(packet.http2, 'length'):
                http2_data['length'] = packet.http2.length

            # Extract headers if present
            headers = {}
            if hasattr(packet.http2, 'header'):
                # This is simplified - would need more complex parsing
                headers['present'] = True

            http2_data['headers'] = headers

            packet_info['http2'] = http2_data

            # Group by stream ID
            if 'stream_id' in http2_data:
                self.sessions[f"HTTP2_{http2_data['stream_id']}"].append(packet_info)

        except Exception as e:
            logger.debug(f"Error parsing HTTP/2 packet: {e}")

    def _organize_sessions(self) -> Dict[str, Any]:
        """Organize parsed packets into sessions and flows."""
        organized_data = {
            'summary': {
                'total_packets': len(self.packets),
                'sessions': {}
            },
            'sessions': {},
            'packets': self.packets
        }

        # Count session types
        for session_key in self.sessions.keys():
            protocol = session_key.split('_')[0]
            if protocol not in organized_data['summary']['sessions']:
                organized_data['summary']['sessions'][protocol] = 0
            organized_data['summary']['sessions'][protocol] += 1

        # Add session details
        for session_key, packets in self.sessions.items():
            organized_data['sessions'][session_key] = {
                'packet_count': len(packets),
                'packets': packets,
                'start_time': min(p['timestamp'] for p in packets) if packets else 0,
                'end_time': max(p['timestamp'] for p in packets) if packets else 0
            }

        return organized_data
