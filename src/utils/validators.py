"""
Validation functions for KumoRFM operations
"""

from typing import Any, Dict, Optional


class ValidationError(Exception):
    """Custom exception for validation errors"""

    pass


def validate_frequency(frequency: float, min_freq: float, max_freq: float) -> bool:
    """
    Validate frequency is within acceptable range

    Args:
        frequency: Frequency in MHz
        min_freq: Minimum allowed frequency
        max_freq: Maximum allowed frequency

    Returns:
        True if valid

    Raises:
        ValidationError: If frequency is out of range
    """
    if not isinstance(frequency, (int, float)):
        raise ValidationError(f"Frequency must be a number, got {type(frequency)}")

    if frequency < min_freq or frequency > max_freq:
        raise ValidationError(
            f"Frequency {frequency} MHz is out of range ({min_freq}-{max_freq} MHz)"
        )

    return True


def validate_gain(gain: float, min_gain: float = 0.0, max_gain: float = 100.0) -> bool:
    """
    Validate gain value

    Args:
        gain: Gain value
        min_gain: Minimum gain
        max_gain: Maximum gain

    Returns:
        True if valid

    Raises:
        ValidationError: If gain is out of range
    """
    if not isinstance(gain, (int, float)):
        raise ValidationError(f"Gain must be a number, got {type(gain)}")

    if gain < min_gain or gain > max_gain:
        raise ValidationError(f"Gain {gain} is out of range ({min_gain}-{max_gain})")

    return True


def validate_device_port(port: str) -> bool:
    """
    Validate device port string

    Args:
        port: Device port (e.g., /dev/ttyUSB0 or COM3)

    Returns:
        True if valid

    Raises:
        ValidationError: If port is invalid
    """
    if not isinstance(port, str):
        raise ValidationError(f"Port must be a string, got {type(port)}")

    if not port.strip():
        raise ValidationError("Port cannot be empty")

    # Basic validation for common patterns
    valid_patterns = ["/dev/", "COM", "tty"]
    if not any(pattern in port for pattern in valid_patterns):
        raise ValidationError(f"Port '{port}' does not match expected patterns")

    return True


def validate_scan_parameters(
    start_freq: float, end_freq: float, step: float, min_freq: float, max_freq: float
) -> bool:
    """
    Validate frequency scan parameters

    Args:
        start_freq: Start frequency
        end_freq: End frequency
        step: Step size
        min_freq: Minimum allowed frequency
        max_freq: Maximum allowed frequency

    Returns:
        True if valid

    Raises:
        ValidationError: If parameters are invalid
    """
    # Validate individual frequencies
    validate_frequency(start_freq, min_freq, max_freq)
    validate_frequency(end_freq, min_freq, max_freq)

    # Check start < end
    if start_freq >= end_freq:
        raise ValidationError(
            f"Start frequency ({start_freq}) must be less than end frequency ({end_freq})"
        )

    # Validate step
    if not isinstance(step, (int, float)):
        raise ValidationError(f"Step must be a number, got {type(step)}")

    if step <= 0:
        raise ValidationError(f"Step must be positive, got {step}")

    if step > (end_freq - start_freq):
        raise ValidationError(
            f"Step ({step}) is larger than frequency range ({end_freq - start_freq})"
        )

    return True


def validate_message(message: str, max_length: int = 10000) -> bool:
    """
    Validate user message

    Args:
        message: User message
        max_length: Maximum allowed length

    Returns:
        True if valid

    Raises:
        ValidationError: If message is invalid
    """
    if not isinstance(message, str):
        raise ValidationError(f"Message must be a string, got {type(message)}")

    if not message.strip():
        raise ValidationError("Message cannot be empty")

    if len(message) > max_length:
        raise ValidationError(
            f"Message too long ({len(message)} chars, max {max_length})"
        )

    return True


def validate_config(config_dict: Dict[str, Any]) -> bool:
    """
    Validate configuration dictionary

    Args:
        config_dict: Configuration dictionary

    Returns:
        True if valid

    Raises:
        ValidationError: If configuration is invalid
    """
    if not isinstance(config_dict, dict):
        raise ValidationError(
            f"Config must be a dictionary, got {type(config_dict)}"
        )

    required_keys = ["llm", "kumorfm", "agent"]
    missing_keys = [key for key in required_keys if key not in config_dict]

    if missing_keys:
        raise ValidationError(f"Missing required config keys: {missing_keys}")

    return True
