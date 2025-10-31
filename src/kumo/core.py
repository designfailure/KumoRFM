"""
KumoRFM Core - Main orchestrator for RF operations
"""

from typing import Any, Dict, List, Optional

from ..utils.config import config
from ..utils.logger import app_logger as logger
from ..utils.validators import ValidationError, validate_frequency
from .device_controller import DeviceController
from .frequency_manager import FrequencyManager
from .rf_monitor import RFMonitor
from .signal_processor import SignalProcessor


class KumoRFM:
    """
    Main KumoRFM system orchestrator

    Coordinates RF monitoring, signal processing, frequency management,
    and device control operations.
    """

    def __init__(self, config_override: Optional[Dict[str, Any]] = None):
        """
        Initialize KumoRFM system

        Args:
            config_override: Optional configuration overrides
        """
        self.config = config
        if config_override:
            # Apply config overrides
            for key, value in config_override.items():
                if hasattr(self.config.kumorfm, key):
                    setattr(self.config.kumorfm, key, value)

        logger.info("Initializing KumoRFM system...")

        # Initialize subsystems
        self.rf_monitor = RFMonitor(self.config.kumorfm)
        self.signal_processor = SignalProcessor(self.config.kumorfm)
        self.frequency_manager = FrequencyManager(self.config.kumorfm)
        self.device_controller = DeviceController(self.config.kumorfm)

        self._connected = False
        self._device_status = {}

        logger.info("KumoRFM system initialized successfully")

    def connect(self) -> bool:
        """
        Connect to KumoRFM device

        Returns:
            True if connection successful
        """
        try:
            logger.info(
                f"Connecting to device on port {self.config.kumorfm.device_port}..."
            )
            self._connected = self.device_controller.connect()

            if self._connected:
                logger.info("Device connected successfully")
                self._device_status = self.device_controller.get_status()
            else:
                logger.warning("Failed to connect to device")

            return self._connected
        except Exception as e:
            logger.error(f"Connection error: {e}")
            return False

    def disconnect(self) -> bool:
        """
        Disconnect from KumoRFM device

        Returns:
            True if disconnection successful
        """
        try:
            if self._connected:
                logger.info("Disconnecting from device...")
                self.device_controller.disconnect()
                self._connected = False
                logger.info("Device disconnected")
            return True
        except Exception as e:
            logger.error(f"Disconnection error: {e}")
            return False

    def is_connected(self) -> bool:
        """Check if device is connected"""
        return self._connected

    def get_status(self) -> Dict[str, Any]:
        """
        Get comprehensive system status

        Returns:
            Dictionary containing system status
        """
        return {
            "connected": self._connected,
            "device": self._device_status if self._connected else {},
            "config": {
                "min_frequency": self.config.kumorfm.min_frequency,
                "max_frequency": self.config.kumorfm.max_frequency,
                "default_gain": self.config.kumorfm.default_gain,
            },
            "features": {
                "rf_monitoring": self.config.features.rf_monitoring,
                "signal_processing": self.config.features.signal_processing,
                "frequency_management": self.config.features.frequency_management,
                "device_control": self.config.features.device_control,
            },
        }

    def execute_function(
        self, function_name: str, **kwargs
    ) -> Dict[str, Any]:
        """
        Execute a KumoRFM function by name

        Args:
            function_name: Name of the function to execute
            **kwargs: Function parameters

        Returns:
            Function execution result

        Raises:
            ValueError: If function doesn't exist
            ValidationError: If parameters are invalid
        """
        logger.info(f"Executing function: {function_name} with params: {kwargs}")

        function_map = {
            # RF Monitoring
            "scan_frequencies": self.rf_monitor.scan_frequencies,
            "monitor_signal": self.rf_monitor.monitor_signal,
            "get_spectrum_data": self.rf_monitor.get_spectrum_data,
            # Signal Processing
            "analyze_signal": self.signal_processor.analyze_signal,
            "filter_signal": self.signal_processor.filter_signal,
            "demodulate_signal": self.signal_processor.demodulate_signal,
            # Frequency Management
            "set_frequency": self.frequency_manager.set_frequency,
            "get_frequency_info": self.frequency_manager.get_frequency_info,
            "optimize_frequency": self.frequency_manager.optimize_frequency,
            # Device Control
            "configure_device": self.device_controller.configure,
            "get_device_status": self.device_controller.get_status,
            "reset_device": self.device_controller.reset,
        }

        if function_name not in function_map:
            raise ValueError(
                f"Unknown function: {function_name}. "
                f"Available: {list(function_map.keys())}"
            )

        try:
            result = function_map[function_name](**kwargs)
            logger.info(f"Function {function_name} executed successfully")
            return {"success": True, "result": result, "function": function_name}
        except ValidationError as e:
            logger.error(f"Validation error in {function_name}: {e}")
            return {"success": False, "error": str(e), "function": function_name}
        except Exception as e:
            logger.error(f"Error executing {function_name}: {e}")
            return {
                "success": False,
                "error": f"Execution error: {str(e)}",
                "function": function_name,
            }

    def get_available_functions(self) -> List[str]:
        """
        Get list of available KumoRFM functions

        Returns:
            List of function names
        """
        return [
            "scan_frequencies",
            "monitor_signal",
            "get_spectrum_data",
            "analyze_signal",
            "filter_signal",
            "demodulate_signal",
            "set_frequency",
            "get_frequency_info",
            "optimize_frequency",
            "configure_device",
            "get_device_status",
            "reset_device",
        ]

    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disconnect()

    def __repr__(self) -> str:
        return f"KumoRFM(connected={self._connected})"
