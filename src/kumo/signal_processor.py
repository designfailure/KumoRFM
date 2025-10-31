"""
Signal Processing Module
Handles signal analysis, filtering, and demodulation
"""

from typing import Any, Dict, List, Optional

import numpy as np
from scipy import signal

from ..utils.logger import app_logger as logger


class SignalProcessor:
    """
    Signal Processing and Analysis

    Provides functionality for analyzing, filtering, and processing RF signals.
    """

    def __init__(self, config):
        """
        Initialize Signal Processor

        Args:
            config: KumoRFM configuration
        """
        self.config = config
        logger.info("SignalProcessor initialized")

    def analyze_signal(
        self, signal_data: List[float], sample_rate: float = 2.4e6
    ) -> Dict[str, Any]:
        """
        Analyze signal and extract characteristics

        Args:
            signal_data: Signal data samples
            sample_rate: Sample rate in Hz

        Returns:
            Dictionary with signal analysis results
        """
        logger.info(f"Analyzing signal ({len(signal_data)} samples, SR={sample_rate})")

        signal_array = np.array(signal_data)

        # Calculate basic statistics
        stats = {
            "mean": float(np.mean(signal_array)),
            "std": float(np.std(signal_array)),
            "min": float(np.min(signal_array)),
            "max": float(np.max(signal_array)),
            "rms": float(np.sqrt(np.mean(signal_array**2))),
        }

        # Calculate power spectrum
        frequencies, power_spectrum = signal.periodogram(
            signal_array, fs=sample_rate, scaling="spectrum"
        )

        # Find dominant frequency
        peak_idx = np.argmax(power_spectrum)
        dominant_freq = frequencies[peak_idx]
        dominant_power = power_spectrum[peak_idx]

        # Calculate bandwidth (3dB bandwidth)
        peak_power_db = 10 * np.log10(dominant_power + 1e-10)
        threshold = peak_power_db - 3
        power_db = 10 * np.log10(power_spectrum + 1e-10)
        bandwidth_indices = np.where(power_db > threshold)[0]

        if len(bandwidth_indices) > 0:
            bandwidth = float(
                frequencies[bandwidth_indices[-1]]
                - frequencies[bandwidth_indices[0]]
            )
        else:
            bandwidth = 0.0

        result = {
            "statistics": stats,
            "dominant_frequency": float(dominant_freq),
            "dominant_power": float(dominant_power),
            "bandwidth_3db": float(bandwidth),
            "sample_rate": float(sample_rate),
            "num_samples": len(signal_data),
            "frequency_spectrum": {
                "frequencies": frequencies[::10].tolist(),  # Downsample for size
                "power": power_spectrum[::10].tolist(),
            },
        }

        logger.info(
            f"Analysis complete. Dominant freq: {dominant_freq:.2f} Hz, BW: {bandwidth:.2f} Hz"
        )

        return result

    def filter_signal(
        self,
        signal_data: List[float],
        filter_type: str = "lowpass",
        cutoff_freq: float = 1e6,
        sample_rate: float = 2.4e6,
        order: int = 5,
    ) -> Dict[str, Any]:
        """
        Filter signal with specified filter type

        Args:
            signal_data: Signal data samples
            filter_type: Filter type ('lowpass', 'highpass', 'bandpass')
            cutoff_freq: Cutoff frequency in Hz (or tuple for bandpass)
            sample_rate: Sample rate in Hz
            order: Filter order

        Returns:
            Dictionary with filtered signal
        """
        logger.info(
            f"Filtering signal: type={filter_type}, cutoff={cutoff_freq}, order={order}"
        )

        signal_array = np.array(signal_data)

        # Design filter
        if filter_type in ["lowpass", "highpass"]:
            nyquist = sample_rate / 2
            normalized_cutoff = cutoff_freq / nyquist
            b, a = signal.butter(order, normalized_cutoff, btype=filter_type)
        elif filter_type == "bandpass":
            # For bandpass, cutoff_freq should be a tuple
            if not isinstance(cutoff_freq, (list, tuple)):
                cutoff_freq = (cutoff_freq * 0.8, cutoff_freq * 1.2)
            nyquist = sample_rate / 2
            normalized_cutoff = [f / nyquist for f in cutoff_freq]
            b, a = signal.butter(order, normalized_cutoff, btype=filter_type)
        else:
            raise ValueError(f"Unknown filter type: {filter_type}")

        # Apply filter
        filtered_signal = signal.filtfilt(b, a, signal_array)

        result = {
            "filter_type": filter_type,
            "cutoff_frequency": cutoff_freq,
            "order": order,
            "sample_rate": float(sample_rate),
            "original_signal": signal_array.tolist(),
            "filtered_signal": filtered_signal.tolist(),
            "num_samples": len(filtered_signal),
        }

        logger.info("Filtering complete")

        return result

    def demodulate_signal(
        self, signal_data: List[float], modulation_type: str = "AM"
    ) -> Dict[str, Any]:
        """
        Demodulate signal

        Args:
            signal_data: Signal data samples (complex IQ or real)
            modulation_type: Modulation type ('AM', 'FM', 'PM')

        Returns:
            Dictionary with demodulated signal
        """
        logger.info(f"Demodulating signal: type={modulation_type}")

        signal_array = np.array(signal_data)

        if modulation_type == "AM":
            # AM demodulation - envelope detection
            if np.iscomplexobj(signal_array):
                demodulated = np.abs(signal_array)
            else:
                # Hilbert transform for envelope
                analytic_signal = signal.hilbert(signal_array)
                demodulated = np.abs(analytic_signal)

        elif modulation_type == "FM":
            # FM demodulation - phase difference
            if np.iscomplexobj(signal_array):
                phase = np.angle(signal_array)
            else:
                analytic_signal = signal.hilbert(signal_array)
                phase = np.angle(analytic_signal)

            # Phase difference (instantaneous frequency)
            demodulated = np.diff(np.unwrap(phase))
            demodulated = np.append(demodulated, demodulated[-1])  # Pad

        elif modulation_type == "PM":
            # PM demodulation
            if np.iscomplexobj(signal_array):
                phase = np.angle(signal_array)
            else:
                analytic_signal = signal.hilbert(signal_array)
                phase = np.angle(analytic_signal)

            demodulated = np.unwrap(phase)

        else:
            raise ValueError(f"Unknown modulation type: {modulation_type}")

        result = {
            "modulation_type": modulation_type,
            "original_signal": signal_array.tolist(),
            "demodulated_signal": demodulated.tolist(),
            "num_samples": len(demodulated),
        }

        logger.info("Demodulation complete")

        return result

    def calculate_snr(
        self, signal_data: List[float], noise_floor: Optional[float] = None
    ) -> float:
        """
        Calculate Signal-to-Noise Ratio

        Args:
            signal_data: Signal data samples
            noise_floor: Known noise floor (if None, estimated)

        Returns:
            SNR in dB
        """
        signal_array = np.array(signal_data)

        signal_power = np.mean(signal_array**2)

        if noise_floor is None:
            # Estimate noise floor from minimum values
            sorted_signal = np.sort(np.abs(signal_array))
            noise_samples = sorted_signal[: len(sorted_signal) // 10]  # Bottom 10%
            noise_power = np.mean(noise_samples**2)
        else:
            noise_power = noise_floor**2

        if noise_power == 0:
            snr_db = float("inf")
        else:
            snr = signal_power / noise_power
            snr_db = 10 * np.log10(snr)

        logger.info(f"SNR calculated: {snr_db:.2f} dB")

        return float(snr_db)
