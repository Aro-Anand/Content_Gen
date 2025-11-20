"""
Enhanced Logging Configuration for Content Generation System
Captures all technical transport and communication details
"""
import logging
import json
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional


class TechnicalFormatter(logging.Formatter):
    """Custom formatter that includes technical details"""
    
    def format(self, record: logging.LogRecord) -> str:
        # Add technical context if available
        if hasattr(record, 'technical_details'):
            record.msg = f"{record.msg} | Technical: {json.dumps(record.technical_details)}"
        
        return super().format(record)


class EnhancedLogger:
    """Enhanced logger with technical detail tracking"""
    
    def __init__(self, name: str, log_dir: str = "logs/agents"):
        self.name = name
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)  # Capture everything
        
        # Remove existing handlers
        self.logger.handlers = []
        
        # File handler with technical details
        file_handler = logging.FileHandler(
            self.log_dir / f"{name}.log",
            mode='a',
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_formatter = TechnicalFormatter(
            '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        self.logger.addHandler(file_handler)
        
        # Console handler (less verbose)
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter(
            '%(levelname)s | %(name)s | %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)
    
    def log_technical(
        self,
        level: str,
        message: str,
        technical_details: Optional[Dict[str, Any]] = None
    ):
        """Log with technical details"""
        log_func = getattr(self.logger, level.lower(), self.logger.info)
        
        if technical_details:
            extra = {'technical_details': technical_details}
            log_func(message, extra=extra)
        else:
            log_func(message)
    
    def log_port_binding(self, port: int, protocol: str, status: str):
        """Log port binding information"""
        self.log_technical(
            'INFO',
            f"Port binding: {port}",
            {
                'port': port,
                'protocol': protocol,
                'status': status,
                'timestamp': datetime.now().isoformat()
            }
        )
    
    def log_agent_communication(
        self,
        event: str,
        from_agent: str,
        to_agent: str,
        method: str,
        message_format: str,
        transport: str,
        details: Optional[Dict[str, Any]] = None
    ):
        """Log agent communication details"""
        tech_details = {
            'event': event,
            'from_agent': from_agent,
            'to_agent': to_agent,
            'method': method,
            'message_format': message_format,
            'transport': transport,
            'timestamp': datetime.now().isoformat()
        }
        
        if details:
            tech_details.update(details)
        
        self.log_technical(
            'INFO',
            f"Communication: {from_agent} -> {to_agent} [{method}]",
            tech_details
        )
    
    def log_protocol_info(
        self,
        protocol_name: str,
        version: str,
        features: list,
        endpoints: Dict[str, Any]
    ):
        """Log protocol information"""
        self.log_technical(
            'INFO',
            f"Protocol initialized: {protocol_name} v{version}",
            {
                'protocol': protocol_name,
                'version': version,
                'features': features,
                'endpoints': endpoints,
                'timestamp': datetime.now().isoformat()
            }
        )
    
    def log_transport_details(
        self,
        transport_type: str,
        local_address: str,
        remote_address: Optional[str],
        status: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Log transport layer details"""
        tech_details = {
            'transport_type': transport_type,
            'local_address': local_address,
            'remote_address': remote_address,
            'status': status,
            'timestamp': datetime.now().isoformat()
        }
        
        if metadata:
            tech_details.update(metadata)
        
        self.log_technical(
            'DEBUG',
            f"Transport: {transport_type} on {local_address}",
            tech_details
        )


class CommunicationLogger:
    """Dedicated logger for A2A communication with JSON formatting"""
    
    def __init__(self, log_file: str = "logs/communication/a2a_communication.log"):
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        
        self.logger = logging.getLogger("a2a_communication")
        self.logger.setLevel(logging.DEBUG)
        self.logger.handlers = []
        
        # JSON file handler
        handler = logging.FileHandler(self.log_file, mode='a', encoding='utf-8')
        handler.setLevel(logging.DEBUG)
        handler.setFormatter(logging.Formatter('%(message)s'))
        self.logger.addHandler(handler)
    
    def log_message(
        self,
        event_type: str,
        message_data: Dict[str, Any],
        transport_info: Dict[str, Any]
    ):
        """Log A2A message with full technical details"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'event_type': event_type,
            'message': message_data,
            'transport': transport_info,
            'protocol': {
                'name': 'A2A',
                'version': '2.0',
                'format': 'JSON-RPC',
                'encoding': 'UTF-8'
            }
        }
        
        self.logger.info(json.dumps(log_entry, indent=2))
    
    def log_agent_registration(
        self,
        agent_id: str,
        agent_info: Dict[str, Any],
        network_info: Dict[str, Any]
    ):
        """Log agent registration with network details"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'event_type': 'agent_registration',
            'agent_id': agent_id,
            'agent_info': agent_info,
            'network': network_info,
            'protocol': 'A2A v2.0'
        }
        
        self.logger.info(json.dumps(log_entry, indent=2))


# Global logger instances
_loggers = {}


def get_technical_logger(name: str) -> EnhancedLogger:
    """Get or create a technical logger"""
    if name not in _loggers:
        _loggers[name] = EnhancedLogger(name)
    return _loggers[name]


def get_communication_logger() -> CommunicationLogger:
    """Get the communication logger singleton"""
    if 'communication' not in _loggers:
        _loggers['communication'] = CommunicationLogger()
    return _loggers['communication']

