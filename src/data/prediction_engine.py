"""Prediction engine for RF data analysis using KumoRFM logic."""

from typing import Dict, List, Optional, Any, Tuple
import numpy as np
from scipy import signal as scipy_signal
from scipy.stats import zscore
from loguru import logger
import pandas as pd


class RFPredictionEngine:
    """Advanced prediction engine for RF data analysis."""

    def __init__(self):
        """Initialize the prediction engine."""
        self.data: Optional[pd.DataFrame] = None
        self.predictions_cache: Dict[str, Any] = {}

    def load_data(self, frequencies: np.ndarray, signal_strengths: np.ndarray, **kwargs):
        """
        Load data for prediction.

        Args:
            frequencies: Array of frequencies
            signal_strengths: Array of signal strengths
            **kwargs: Additional data columns
        """
        data_dict = {
            'frequency': frequencies,
            'signal_strength': signal_strengths
        }
        data_dict.update(kwargs)

        self.data = pd.DataFrame(data_dict)
        logger.info(f"Loaded {len(self.data)} samples for prediction")

    def detect_anomalies(self, method: str = 'zscore', threshold: float = 3.0) -> Dict[str, Any]:
        """
        Detect anomalous frequency/signal patterns.

        Args:
            method: Detection method ('zscore', 'iqr', 'isolation')
            threshold: Threshold for anomaly detection

        Returns:
            Dictionary with anomaly detection results
        """
        if self.data is None or len(self.data) == 0:
            raise ValueError("No data loaded")

        anomalies = []
        signal_data = self.data['signal_strength'].values

        if method == 'zscore':
            # Z-score method
            z_scores = np.abs(zscore(signal_data))
            anomaly_indices = np.where(z_scores > threshold)[0]

            for idx in anomaly_indices:
                anomalies.append({
                    'index': int(idx),
                    'frequency_mhz': float(self.data.iloc[idx]['frequency']),
                    'signal_strength_dbm': float(self.data.iloc[idx]['signal_strength']),
                    'z_score': float(z_scores[idx]),
                    'type': 'outlier' if z_scores[idx] > 0 else 'weak_signal'
                })

        elif method == 'iqr':
            # Interquartile range method
            q1 = np.percentile(signal_data, 25)
            q3 = np.percentile(signal_data, 75)
            iqr = q3 - q1
            lower_bound = q1 - threshold * iqr
            upper_bound = q3 + threshold * iqr

            anomaly_mask = (signal_data < lower_bound) | (signal_data > upper_bound)
            anomaly_indices = np.where(anomaly_mask)[0]

            for idx in anomaly_indices:
                anomalies.append({
                    'index': int(idx),
                    'frequency_mhz': float(self.data.iloc[idx]['frequency']),
                    'signal_strength_dbm': float(self.data.iloc[idx]['signal_strength']),
                    'iqr_bounds': (float(lower_bound), float(upper_bound)),
                    'type': 'upper_outlier' if signal_data[idx] > upper_bound else 'lower_outlier'
                })

        else:
            raise ValueError(f"Unknown anomaly detection method: {method}")

        logger.info(f"Detected {len(anomalies)} anomalies using {method} method")

        return {
            'method': method,
            'threshold': threshold,
            'anomaly_count': len(anomalies),
            'anomalies': anomalies,
            'anomaly_rate': len(anomalies) / len(self.data) * 100
        }

    def find_spectrum_peaks(self,
                           height: Optional[float] = None,
                           distance: int = 5,
                           prominence: float = 3.0) -> List[Dict[str, Any]]:
        """
        Find spectral peaks using signal processing.

        Args:
            height: Minimum height of peaks (default: mean signal)
            distance: Minimum distance between peaks
            prominence: Required prominence of peaks

        Returns:
            List of detected peaks with properties
        """
        if self.data is None or len(self.data) == 0:
            raise ValueError("No data loaded")

        signal_data = self.data['signal_strength'].values
        frequencies = self.data['frequency'].values

        # Set default height to mean if not specified
        if height is None:
            height = float(np.mean(signal_data))

        # Find peaks
        peak_indices, properties = scipy_signal.find_peaks(
            signal_data,
            height=height,
            distance=distance,
            prominence=prominence
        )

        peaks = []
        for i, idx in enumerate(peak_indices):
            peak_info = {
                'rank': i + 1,
                'index': int(idx),
                'frequency_mhz': float(frequencies[idx]),
                'signal_strength_dbm': float(signal_data[idx]),
                'prominence': float(properties['prominences'][i]),
                'peak_height': float(properties['peak_heights'][i])
            }

            # Add width info if available
            if 'widths' in properties:
                peak_info['width'] = float(properties['widths'][i])

            peaks.append(peak_info)

        # Sort by signal strength
        peaks.sort(key=lambda x: x['signal_strength_dbm'], reverse=True)

        # Update ranks
        for i, peak in enumerate(peaks):
            peak['rank'] = i + 1

        logger.info(f"Found {len(peaks)} spectral peaks")
        return peaks

    def predict_interference_zones(self, sensitivity: float = 0.7) -> List[Dict[str, Any]]:
        """
        Predict potential interference zones based on signal patterns.

        Args:
            sensitivity: Sensitivity for interference detection (0-1)

        Returns:
            List of predicted interference zones
        """
        if self.data is None or len(self.data) == 0:
            raise ValueError("No data loaded")

        interference_zones = []
        signal_data = self.data['signal_strength'].values
        frequencies = self.data['frequency'].values

        # Calculate signal variance in windows
        window_size = max(5, int(len(signal_data) * 0.05))  # 5% window or min 5 samples
        stride = max(1, window_size // 2)

        for i in range(0, len(signal_data) - window_size, stride):
            window = signal_data[i:i + window_size]
            freq_window = frequencies[i:i + window_size]

            variance = np.var(window)
            mean_signal = np.mean(window)

            # High variance or unusually high signals might indicate interference
            variance_threshold = np.var(signal_data) * (1 + sensitivity)
            signal_threshold = np.mean(signal_data) + sensitivity * np.std(signal_data)

            if variance > variance_threshold or mean_signal > signal_threshold:
                interference_zones.append({
                    'frequency_range_mhz': (float(freq_window[0]), float(freq_window[-1])),
                    'center_frequency_mhz': float(np.mean(freq_window)),
                    'avg_signal_dbm': float(mean_signal),
                    'variance': float(variance),
                    'confidence': min(100, float((variance / variance_threshold) * 100)),
                    'type': 'high_variance' if variance > variance_threshold else 'strong_signal'
                })

        # Merge overlapping zones
        interference_zones = self._merge_overlapping_zones(interference_zones)

        logger.info(f"Predicted {len(interference_zones)} interference zones")
        return interference_zones

    def _merge_overlapping_zones(self, zones: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Merge overlapping frequency zones."""
        if not zones:
            return []

        # Sort by start frequency
        zones.sort(key=lambda x: x['frequency_range_mhz'][0])

        merged = [zones[0]]

        for current in zones[1:]:
            last = merged[-1]

            # Check if zones overlap
            if current['frequency_range_mhz'][0] <= last['frequency_range_mhz'][1]:
                # Merge zones
                last['frequency_range_mhz'] = (
                    last['frequency_range_mhz'][0],
                    max(last['frequency_range_mhz'][1], current['frequency_range_mhz'][1])
                )
                last['center_frequency_mhz'] = np.mean(last['frequency_range_mhz'])
                last['confidence'] = max(last['confidence'], current['confidence'])
            else:
                merged.append(current)

        return merged

    def predict_optimal_channels(self,
                                 channel_bandwidth: float = 0.2,
                                 min_separation: float = 0.5,
                                 top_n: int = 5) -> List[Dict[str, Any]]:
        """
        Predict optimal channels for transmission.

        Args:
            channel_bandwidth: Required channel bandwidth in MHz
            min_separation: Minimum separation from interference in MHz
            top_n: Number of channels to recommend

        Returns:
            List of recommended channels
        """
        if self.data is None or len(self.data) == 0:
            raise ValueError("No data loaded")

        # Get interference zones
        interference_zones = self.predict_interference_zones(sensitivity=0.6)

        # Create candidate channels
        frequencies = self.data['frequency'].values
        signal_data = self.data['signal_strength'].values

        candidates = []

        for i in range(len(frequencies)):
            center_freq = frequencies[i]
            channel_start = center_freq - channel_bandwidth / 2
            channel_end = center_freq + channel_bandwidth / 2

            # Check if channel overlaps with interference
            is_clear = True
            for zone in interference_zones:
                zone_start = zone['frequency_range_mhz'][0] - min_separation
                zone_end = zone['frequency_range_mhz'][1] + min_separation

                if not (channel_end < zone_start or channel_start > zone_end):
                    is_clear = False
                    break

            if is_clear:
                # Calculate average signal in channel
                channel_mask = (frequencies >= channel_start) & (frequencies <= channel_end)
                if np.any(channel_mask):
                    avg_signal = np.mean(signal_data[channel_mask])
                    signal_std = np.std(signal_data[channel_mask])

                    # Score based on signal quality (prefer moderate, stable signals)
                    quality_score = 100 - abs(avg_signal - np.mean(signal_data)) - signal_std * 10
                    quality_score = max(0, min(100, quality_score))

                    candidates.append({
                        'center_frequency_mhz': float(center_freq),
                        'channel_range_mhz': (float(channel_start), float(channel_end)),
                        'bandwidth_mhz': channel_bandwidth,
                        'avg_signal_dbm': float(avg_signal),
                        'signal_stability': float(signal_std),
                        'quality_score': float(quality_score),
                        'interference_free': True
                    })

        # Sort by quality score
        candidates.sort(key=lambda x: x['quality_score'], reverse=True)

        # Select top N non-overlapping channels
        selected_channels = []
        for candidate in candidates:
            # Check if it overlaps with already selected channels
            overlaps = False
            for selected in selected_channels:
                if not (candidate['channel_range_mhz'][1] < selected['channel_range_mhz'][0] or
                       candidate['channel_range_mhz'][0] > selected['channel_range_mhz'][1]):
                    overlaps = True
                    break

            if not overlaps:
                selected_channels.append(candidate)
                if len(selected_channels) >= top_n:
                    break

        # Add ranks
        for i, channel in enumerate(selected_channels):
            channel['rank'] = i + 1

        logger.info(f"Predicted {len(selected_channels)} optimal channels")
        return selected_channels

    def analyze_temporal_patterns(self) -> Dict[str, Any]:
        """
        Analyze temporal patterns if timestamp data is available.

        Returns:
            Dictionary with temporal analysis results
        """
        if self.data is None or len(self.data) == 0:
            raise ValueError("No data loaded")

        if 'timestamp' not in self.data.columns:
            return {
                'status': 'no_temporal_data',
                'message': 'No timestamp data available for temporal analysis'
            }

        # Sort by timestamp
        temporal_data = self.data.sort_values('timestamp')

        # Calculate signal change rate
        signal_diff = np.diff(temporal_data['signal_strength'].values)
        freq_diff = np.diff(temporal_data['frequency'].values)

        patterns = {
            'total_duration': 'unknown',
            'signal_change_rate': {
                'mean_dbm_per_sample': float(np.mean(np.abs(signal_diff))),
                'max_change_dbm': float(np.max(np.abs(signal_diff))),
                'std_change_dbm': float(np.std(signal_diff))
            },
            'frequency_drift': {
                'mean_mhz_per_sample': float(np.mean(np.abs(freq_diff))),
                'max_drift_mhz': float(np.max(np.abs(freq_diff)))
            },
            'stability_score': 0.0
        }

        # Calculate stability score (lower variance = higher stability)
        signal_variance = np.var(temporal_data['signal_strength'].values)
        max_variance = np.var(np.random.uniform(
            temporal_data['signal_strength'].min(),
            temporal_data['signal_strength'].max(),
            len(temporal_data)
        ))
        stability_score = max(0, 100 - (signal_variance / max_variance * 100))
        patterns['stability_score'] = float(stability_score)

        logger.info("Completed temporal pattern analysis")
        return patterns

    def generate_prediction_report(self, include_all: bool = True) -> Dict[str, Any]:
        """
        Generate comprehensive prediction report.

        Args:
            include_all: Include all analysis types

        Returns:
            Comprehensive prediction report
        """
        if self.data is None or len(self.data) == 0:
            raise ValueError("No data loaded")

        report = {
            'dataset_info': {
                'total_samples': len(self.data),
                'frequency_range_mhz': (
                    float(self.data['frequency'].min()),
                    float(self.data['frequency'].max())
                ),
                'signal_range_dbm': (
                    float(self.data['signal_strength'].min()),
                    float(self.data['signal_strength'].max())
                )
            }
        }

        if include_all:
            try:
                report['spectral_peaks'] = self.find_spectrum_peaks()[:10]
            except Exception as e:
                logger.warning(f"Failed to find spectral peaks: {e}")
                report['spectral_peaks'] = []

            try:
                report['anomalies'] = self.detect_anomalies()
            except Exception as e:
                logger.warning(f"Failed to detect anomalies: {e}")
                report['anomalies'] = {'anomaly_count': 0}

            try:
                report['interference_zones'] = self.predict_interference_zones()
            except Exception as e:
                logger.warning(f"Failed to predict interference zones: {e}")
                report['interference_zones'] = []

            try:
                report['optimal_channels'] = self.predict_optimal_channels()
            except Exception as e:
                logger.warning(f"Failed to predict optimal channels: {e}")
                report['optimal_channels'] = []

            try:
                report['temporal_patterns'] = self.analyze_temporal_patterns()
            except Exception as e:
                logger.warning(f"Failed to analyze temporal patterns: {e}")
                report['temporal_patterns'] = {'status': 'failed'}

        logger.success("Generated comprehensive prediction report")
        return report

    def query_predictions(self, query_type: str, **params) -> Any:
        """
        Query predictions based on type and parameters.

        Args:
            query_type: Type of query ('peaks', 'anomalies', 'channels', 'interference')
            **params: Query-specific parameters

        Returns:
            Query results
        """
        if self.data is None or len(self.data) == 0:
            raise ValueError("No data loaded")

        if query_type == 'peaks':
            return self.find_spectrum_peaks(**params)
        elif query_type == 'anomalies':
            return self.detect_anomalies(**params)
        elif query_type == 'channels':
            return self.predict_optimal_channels(**params)
        elif query_type == 'interference':
            return self.predict_interference_zones(**params)
        elif query_type == 'temporal':
            return self.analyze_temporal_patterns()
        elif query_type == 'full_report':
            return self.generate_prediction_report(**params)
        else:
            raise ValueError(f"Unknown query type: {query_type}")
