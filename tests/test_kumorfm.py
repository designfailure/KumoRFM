"""
Tests for KumoRFM Core
"""

import pytest

from src.kumo.core import KumoRFM


def test_kumorfm_initialization():
    """Test KumoRFM initialization"""
    kumorfm = KumoRFM()
    assert kumorfm is not None
    assert kumorfm.config is not None


def test_get_status():
    """Test get_status method"""
    kumorfm = KumoRFM()
    status = kumorfm.get_status()

    assert isinstance(status, dict)
    assert "connected" in status
    assert "config" in status
    assert "features" in status


def test_get_available_functions():
    """Test getting available functions"""
    kumorfm = KumoRFM()
    functions = kumorfm.get_available_functions()

    assert isinstance(functions, list)
    assert len(functions) > 0
    assert "scan_frequencies" in functions
    assert "monitor_signal" in functions


def test_scan_frequencies():
    """Test frequency scanning"""
    kumorfm = KumoRFM()
    result = kumorfm.execute_function(
        "scan_frequencies", start_freq=100.0, end_freq=110.0, step=1.0
    )

    assert result["success"] is True
    assert "result" in result
    assert "peak_frequency" in result["result"]


def test_invalid_function():
    """Test calling invalid function"""
    kumorfm = KumoRFM()

    with pytest.raises(ValueError):
        kumorfm.execute_function("invalid_function")


def test_context_manager():
    """Test using KumoRFM as context manager"""
    with KumoRFM() as kumorfm:
        assert kumorfm is not None
        status = kumorfm.get_status()
        assert status is not None
