"""
RF Monitoring Module
Handles frequency scanning and signal monitoring
"""

import time
from typing import Any, Dict, List, Optional

import numpy as np

from ..utils.logger import app_logger as logger
from ..utils.validators import validate_frequency, validate_scan_parameters


class RFMonitor:
    """
    RF Monitoring and Spectrum Analysis

    Provides functionality for scanning frequencies, monitoring signals,
    and collecting spectrum data.
    """

    def __init__(self, config):
        """
        Initialize RF Monitor

        Args:
            config: KumoRFM configuration
        """
        self.config = config
        self.min_freq = config.min_frequency
        self.max_freq = config.max_frequency
        self.current_frequency = None
        self.last_scan_result = None

        logger.info(
            f"RFMonitor initialized (Range: {self.min_freq}-{self.max_freq} MHz)"
        )

    def scan_frequencies(
        self, start_freq: float, end_freq: float, step: float = 0.1
    ) -> Dict[str, Any]:
        """
        Scan frequency range and collect signal data

        Args:
            start_freq: Starting frequency in MHz
            end_freq: Ending frequency in MHz
            step: Step size in MHz

        Returns:
            Dictionary with scan results
        """
        logger.info(f"Scanning frequencies: {start_freq}-{end_freq} MHz, step={step}")

        # Validate parameters
        validate_scan_parameters(
            start_freq, end_freq, step, self.min_freq, self.max_freq
        )

        # Generate frequency points
        frequencies = np.arange(start_freq, end_freq + step, step)
        num_points = len(frequencies)

        logger.info(f"Scanning {num_points} frequency points...")

        # Simulate scanning (in real implementation, this would interact with hardware)
        signal_strengths = []
        for freq in frequencies:
            # Simulate signal strength measurement
            # In real implementation: measure actual signal at this frequency
            strength = self._simulate_signal_strength(freq)
            signal_strengths.append(strength)

        # Find peak signal
        max_idx = np.argmax(signal_strengths)
        peak_freq = frequencies[max_idx]
        peak_strength = signal_strengths[max_idx]

        result = {
            "start_frequency": float(start_freq),
            "end_frequency": float(end_freq),
            "step": float(step),
            "num_points": int(num_points),
            "frequencies": frequencies.tolist(),
            "signal_strengths": signal_strengths,
            "peak_frequency": float(peak_freq),
            "peak_strength": float(peak_strength),
            "timestamp": time.time(),
            "unit": "dBm",
        }

        self.last_scan_result = result
        logger.info(
            f"Scan complete. Peak signal: {peak_strength:.2f} dBm at {peak_freq:.2f} MHz"
        )

        return result

    def monitor_signal(
        self, frequency: float, duration: float = 10.0, interval: float = 0.1
    ) -> Dict[str, Any]:
        """
        Monitor signal at specific frequency over time

        Args:
            frequency: Frequency to monitor in MHz
            duration: Monitoring duration in seconds
            interval: Sampling interval in seconds

        Returns:
            Dictionary with monitoring results
        """
        logger.info(
            f"Monitoring signal at {frequency} MHz for {duration}s (interval={interval}s)"
        )

        # Validate frequency
        validate_frequency(frequency, self.min_freq, self.max_freq)

        # Calculate number of samples
        num_samples = int(duration / interval)
        timestamps = []
        signal_values = []

        start_time = time.time()

        for i in range(num_samples):
            current_time = time.time() - start_time
            signal = self._simulate_signal_strength(frequency, time_variant=True)

            timestamps.append(current_time)
            signal_values.append(signal)

            if interval > 0:
                time.sleep(interval)

        # Calculate statistics
        signal_array = np.array(signal_values)
        stats = {
            "mean": float(np.mean(signal_array)),
            "std": float(np.std(signal_array)),
            "min": float(np.min(signal_array)),
            "max": float(np.max(signal_array)),
            "median": float(np.median(signal_array)),
        }

        result = {
            "frequency": float(frequency),
            "duration": float(duration),
            "interval": float(interval),
            "num_samples": int(num_samples),
            "timestamps": timestamps,
            "signal_values": signal_values,
            "statistics": stats,
            "unit": "dBm",
        }

        logger.info(
            f"Monitoring complete. Mean signal: {stats['mean']:.2f} dBm, Std: {stats['std']:.2f}"
        )

        return result

    def get_spectrum_data(
        self, center_freq: Optional[float] = None, span: float = 10.0
    ) -> Dict[str, Any]:
        """
        Get current spectrum data around center frequency

        Args:
            center_freq: Center frequency in MHz (None = current frequency)
            span: Frequency span in MHz

        Returns:
            Dictionary with spectrum data
        """
        if center_freq is None:
            if self.current_frequency is None:
                center_freq = (self.min_freq + self.max_freq) / 2
            else:
                center_freq = self.current_frequency

        logger.info(
            f"Getting spectrum data: center={center_freq} MHz, span={span} MHz"
        )

        # Validate center frequency
        validate_frequency(center_freq, self.min_freq, self.max_freq)

        # Calculate frequency range
        start_freq = max(center_freq - span / 2, self.min_freq)
        end_freq = min(center_freq + span / 2, self.max_freq)

        # Use scan_frequencies to get spectrum
        return self.scan_frequencies(start_freq, end_freq, step=span / 100)

    def _simulate_signal_strength(
        self, frequency: float, time_variant: bool = False
    ) -> float:
        """
        Simulate signal strength measurement
        In real implementation, this would interface with actual RF hardware

        Args:
            frequency: Frequency in MHz
            time_variant: Add time-based variation

        Returns:
            Signal strength in dBm
        """
        # Base signal strength (simulated)
        base_strength = -80.0

        # Add frequency-dependent variation (simulate some peaks)
        freq_variation = 20 * np.sin(frequency / 100) + 10 * np.cos(frequency / 50)

        # Add random noise
        noise = np.random.normal(0, 5)

        # Add time variation if requested
        time_variation = 0
        if time_variant:
            time_variation = 3 * np.sin(time.time())

        signal_strength = base_strength + freq_variation + noise + time_variation

        return float(signal_strength)

    def get_current_frequency(self) -> Optional[float]:
        """Get current monitoring frequency"""
        return self.current_frequency

    def set_current_frequency(self, frequency: float):
        """Set current monitoring frequency"""
        validate_frequency(frequency, self.min_freq, self.max_freq)
        self.current_frequency = frequency
        logger.info(f"Current frequency set to {frequency} MHz")
