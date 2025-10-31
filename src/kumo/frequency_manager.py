"""
Frequency Management Module
Handles frequency tuning, optimization, and management
"""

from typing import Any, Dict, List, Optional

import numpy as np

from ..utils.logger import app_logger as logger
from ..utils.validators import validate_frequency


class FrequencyManager:
    """
    Frequency Management and Optimization

    Provides functionality for frequency tuning, channel management,
    and frequency optimization.
    """

    def __init__(self, config):
        """
        Initialize Frequency Manager

        Args:
            config: KumoRFM configuration
        """
        self.config = config
        self.min_freq = config.min_frequency
        self.max_freq = config.max_frequency
        self.current_frequency = None
        self.frequency_history = []
        self.channel_map = {}

        logger.info(
            f"FrequencyManager initialized (Range: {self.min_freq}-{self.max_freq} MHz)"
        )

    def set_frequency(self, frequency: float, gain: Optional[float] = None) -> Dict[str, Any]:
        """
        Set operating frequency

        Args:
            frequency: Target frequency in MHz
            gain: Optional gain setting

        Returns:
            Dictionary with operation result
        """
        logger.info(f"Setting frequency to {frequency} MHz")

        # Validate frequency
        validate_frequency(frequency, self.min_freq, self.max_freq)

        # In real implementation, this would send command to hardware
        self.current_frequency = frequency
        self.frequency_history.append({
            "frequency": frequency,
            "gain": gain or self.config.default_gain,
            "timestamp": np.datetime64("now")
        })

        result = {
            "frequency": float(frequency),
            "gain": float(gain or self.config.default_gain),
            "status": "success",
            "message": f"Frequency set to {frequency} MHz"
        }

        logger.info(f"Frequency set successfully: {frequency} MHz")

        return result

    def get_frequency_info(self, frequency: float) -> Dict[str, Any]:
        """
        Get information about a specific frequency

        Args:
            frequency: Frequency in MHz

        Returns:
            Dictionary with frequency information
        """
        logger.info(f"Getting info for frequency {frequency} MHz")

        validate_frequency(frequency, self.min_freq, self.max_freq)

        # Determine frequency band
        band = self._determine_band(frequency)

        # Check if frequency is in use
        in_use = frequency in [h["frequency"] for h in self.frequency_history[-10:]]

        # Calculate channel number (simplified)
        channel = int((frequency - self.min_freq) / 0.025)

        result = {
            "frequency": float(frequency),
            "band": band,
            "channel": channel,
            "in_use": in_use,
            "range": {
                "min": float(self.min_freq),
                "max": float(self.max_freq)
            },
            "wavelength_m": float(299.792458 / frequency),  # c/f in meters
        }

        logger.info(f"Frequency info retrieved: Band={band}, Channel={channel}")

        return result

    def optimize_frequency(
        self,
        start_freq: float,
        end_freq: float,
        criteria: str = "strongest",
        avoid_interference: bool = True
    ) -> Dict[str, Any]:
        """
        Find optimal frequency in range based on criteria

        Args:
            start_freq: Start frequency in MHz
            end_freq: End frequency in MHz
            criteria: Optimization criteria ('strongest', 'clearest', 'least_interference')
            avoid_interference: Avoid known interference frequencies

        Returns:
            Dictionary with optimal frequency and details
        """
        logger.info(
            f"Optimizing frequency: {start_freq}-{end_freq} MHz, criteria={criteria}"
        )

        validate_frequency(start_freq, self.min_freq, self.max_freq)
        validate_frequency(end_freq, self.min_freq, self.max_freq)

        # Simulate scanning and finding optimal frequency
        # In real implementation, this would use actual RF measurements
        frequencies = np.arange(start_freq, end_freq, 0.1)
        scores = []

        for freq in frequencies:
            if criteria == "strongest":
                # Simulate signal strength
                score = self._simulate_signal_score(freq)
            elif criteria == "clearest":
                # Simulate clarity (inverse of interference)
                score = 100 - self._simulate_interference_level(freq)
            elif criteria == "least_interference":
                # Minimize interference
                score = 100 - self._simulate_interference_level(freq)
            else:
                score = 50  # Default

            # Apply interference avoidance
            if avoid_interference and self._is_interference_frequency(freq):
                score *= 0.5

            scores.append(score)

        # Find optimal frequency
        optimal_idx = np.argmax(scores)
        optimal_freq = frequencies[optimal_idx]
        optimal_score = scores[optimal_idx]

        result = {
            "optimal_frequency": float(optimal_freq),
            "score": float(optimal_score),
            "criteria": criteria,
            "search_range": {
                "start": float(start_freq),
                "end": float(end_freq)
            },
            "alternatives": [
                {
                    "frequency": float(frequencies[i]),
                    "score": float(scores[i])
                }
                for i in np.argsort(scores)[-5:][::-1]  # Top 5
            ]
        }

        logger.info(
            f"Optimal frequency found: {optimal_freq:.2f} MHz (score: {optimal_score:.2f})"
        )

        return result

    def get_channel_map(self, band: Optional[str] = None) -> Dict[str, Any]:
        """
        Get channel map for frequency band

        Args:
            band: Band name (None = all bands)

        Returns:
            Dictionary with channel mappings
        """
        logger.info(f"Getting channel map for band: {band or 'all'}")

        # Define some common bands and channels
        channel_maps = {
            "FM": {
                "range": (88.0, 108.0),
                "channels": [(88.0 + i * 0.2, f"FM-{i}") for i in range(100)]
            },
            "VHF": {
                "range": (30.0, 300.0),
                "channels": [(30.0 + i * 1.0, f"VHF-{i}") for i in range(270)]
            },
            "UHF": {
                "range": (300.0, 1000.0),
                "channels": [(300.0 + i * 2.0, f"UHF-{i}") for i in range(350)]
            },
        }

        if band and band in channel_maps:
            result = {band: channel_maps[band]}
        else:
            result = channel_maps

        return result

    def _determine_band(self, frequency: float) -> str:
        """Determine frequency band"""
        if frequency < 30:
            return "HF"
        elif frequency < 88:
            return "VHF-LOW"
        elif frequency <= 108:
            return "FM"
        elif frequency < 174:
            return "VHF-II"
        elif frequency < 216:
            return "VHF-III"
        elif frequency < 470:
            return "UHF-IV"
        elif frequency < 890:
            return "UHF-V"
        else:
            return "UHF-HIGH"

    def _simulate_signal_score(self, frequency: float) -> float:
        """Simulate signal quality score"""
        # Random score with some frequency-dependent variation
        base_score = 50 + 30 * np.sin(frequency / 100)
        noise = np.random.normal(0, 10)
        return float(np.clip(base_score + noise, 0, 100))

    def _simulate_interference_level(self, frequency: float) -> float:
        """Simulate interference level"""
        # Some frequencies have more interference
        interference = 20 * np.sin(frequency / 50) ** 2
        noise = np.random.normal(0, 5)
        return float(np.clip(interference + noise, 0, 100))

    def _is_interference_frequency(self, frequency: float) -> bool:
        """Check if frequency is known to have interference"""
        # Define some common interference frequencies
        interference_freqs = [100.0, 200.0, 300.0, 500.0, 1000.0]
        tolerance = 1.0  # MHz

        for int_freq in interference_freqs:
            if abs(frequency - int_freq) < tolerance:
                return True
        return False

    def get_current_frequency(self) -> Optional[float]:
        """Get current frequency"""
        return self.current_frequency

    def get_frequency_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get frequency history"""
        return self.frequency_history[-limit:]
