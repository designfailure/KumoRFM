"""XLS/XLSX file processor for KumoRFM data analysis and predictions."""

from typing import Dict, List, Optional, Tuple, Any
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime
from loguru import logger


class XLSDataProcessor:
    """Process XLS/XLSX files containing RF measurement data."""

    def __init__(self):
        """Initialize the XLS processor."""
        self.data: Optional[pd.DataFrame] = None
        self.filename: Optional[str] = None
        self.metadata: Dict[str, Any] = {}

    def load_file(self, file_path: str) -> Dict[str, Any]:
        """
        Load and validate XLS/XLSX file.

        Args:
            file_path: Path to the XLS/XLSX file

        Returns:
            Dictionary with load status and basic info

        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format is invalid
        """
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        if path.suffix.lower() not in ['.xls', '.xlsx']:
            raise ValueError(f"Invalid file format: {path.suffix}. Expected .xls or .xlsx")

        logger.info(f"Loading XLS file: {file_path}")

        try:
            # Try to read the file
            self.data = pd.read_excel(file_path, engine='openpyxl' if path.suffix == '.xlsx' else 'xlrd')
            self.filename = path.name

            # Extract metadata
            self.metadata = {
                'filename': self.filename,
                'rows': len(self.data),
                'columns': len(self.data.columns),
                'column_names': list(self.data.columns),
                'loaded_at': datetime.now().isoformat(),
                'file_size_kb': path.stat().st_size / 1024
            }

            logger.success(f"Successfully loaded {self.filename}: {self.metadata['rows']} rows, {self.metadata['columns']} columns")

            return {
                'status': 'success',
                'message': f"Successfully loaded {self.filename}",
                'metadata': self.metadata
            }

        except Exception as e:
            logger.error(f"Failed to load XLS file: {e}")
            raise ValueError(f"Failed to load XLS file: {str(e)}")

    def detect_data_structure(self) -> Dict[str, Any]:
        """
        Detect the structure and type of data in the loaded file.

        Returns:
            Dictionary describing the detected data structure
        """
        if self.data is None:
            raise ValueError("No data loaded. Call load_file() first.")

        structure = {
            'has_frequency_data': False,
            'has_signal_data': False,
            'has_timestamp_data': False,
            'frequency_column': None,
            'signal_column': None,
            'timestamp_column': None,
            'detected_columns': {}
        }

        # Detect frequency columns
        freq_keywords = ['freq', 'frequency', 'frekvenca', 'f', 'mhz', 'ghz']
        for col in self.data.columns:
            col_lower = str(col).lower()
            if any(kw in col_lower for kw in freq_keywords):
                structure['has_frequency_data'] = True
                structure['frequency_column'] = col
                structure['detected_columns']['frequency'] = col
                break

        # Detect signal/power columns
        signal_keywords = ['signal', 'power', 'strength', 'moč', 'jakost', 'dbm', 'db', 'rssi', 'level']
        for col in self.data.columns:
            col_lower = str(col).lower()
            if any(kw in col_lower for kw in signal_keywords):
                structure['has_signal_data'] = True
                structure['signal_column'] = col
                structure['detected_columns']['signal'] = col
                break

        # Detect timestamp columns
        time_keywords = ['time', 'timestamp', 'date', 'datetime', 'čas', 'datum']
        for col in self.data.columns:
            col_lower = str(col).lower()
            if any(kw in col_lower for kw in time_keywords):
                structure['has_timestamp_data'] = True
                structure['timestamp_column'] = col
                structure['detected_columns']['timestamp'] = col
                break

        # Detect other potential columns
        for col in self.data.columns:
            if col not in structure['detected_columns'].values():
                col_lower = str(col).lower()
                if 'quality' in col_lower or 'kakovost' in col_lower:
                    structure['detected_columns']['quality'] = col
                elif 'snr' in col_lower or 'noise' in col_lower or 'šum' in col_lower:
                    structure['detected_columns']['snr'] = col
                elif 'bandwidth' in col_lower or 'bw' in col_lower or 'pasovna' in col_lower:
                    structure['detected_columns']['bandwidth'] = col

        logger.info(f"Detected data structure: {structure}")
        return structure

    def get_data_summary(self) -> Dict[str, Any]:
        """
        Get statistical summary of the loaded data.

        Returns:
            Dictionary with data statistics
        """
        if self.data is None:
            raise ValueError("No data loaded. Call load_file() first.")

        structure = self.detect_data_structure()
        summary = {
            'total_rows': len(self.data),
            'columns': list(self.data.columns),
            'data_types': {col: str(dtype) for col, dtype in self.data.dtypes.items()},
            'missing_values': self.data.isnull().sum().to_dict(),
            'structure': structure
        }

        # Add statistics for numeric columns
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            summary['statistics'] = {}
            for col in numeric_cols:
                summary['statistics'][col] = {
                    'min': float(self.data[col].min()),
                    'max': float(self.data[col].max()),
                    'mean': float(self.data[col].mean()),
                    'median': float(self.data[col].median()),
                    'std': float(self.data[col].std())
                }

        # Frequency range if detected
        if structure['has_frequency_data']:
            freq_col = structure['frequency_column']
            summary['frequency_range'] = {
                'min_mhz': float(self.data[freq_col].min()),
                'max_mhz': float(self.data[freq_col].max()),
                'range_mhz': float(self.data[freq_col].max() - self.data[freq_col].min()),
                'samples': len(self.data)
            }

        return summary

    def prepare_for_analysis(self) -> Dict[str, Any]:
        """
        Prepare data for KumoRFM analysis.

        Returns:
            Dictionary with prepared data arrays and metadata
        """
        if self.data is None:
            raise ValueError("No data loaded. Call load_file() first.")

        structure = self.detect_data_structure()

        if not structure['has_frequency_data'] and not structure['has_signal_data']:
            raise ValueError("Data must contain at least frequency or signal columns for analysis")

        prepared_data = {
            'frequencies': None,
            'signal_strengths': None,
            'timestamps': None,
            'additional_data': {},
            'structure': structure
        }

        # Extract frequency data
        if structure['has_frequency_data']:
            freq_col = structure['frequency_column']
            prepared_data['frequencies'] = self.data[freq_col].values
            logger.debug(f"Extracted {len(prepared_data['frequencies'])} frequency values")

        # Extract signal data
        if structure['has_signal_data']:
            signal_col = structure['signal_column']
            prepared_data['signal_strengths'] = self.data[signal_col].values
            logger.debug(f"Extracted {len(prepared_data['signal_strengths'])} signal values")

        # Extract timestamp data
        if structure['has_timestamp_data']:
            time_col = structure['timestamp_column']
            prepared_data['timestamps'] = self.data[time_col].values
            logger.debug(f"Extracted {len(prepared_data['timestamps'])} timestamp values")

        # Extract additional columns
        for key, col in structure['detected_columns'].items():
            if key not in ['frequency', 'signal', 'timestamp']:
                prepared_data['additional_data'][key] = self.data[col].values

        return prepared_data

    def find_peak_frequencies(self, top_n: int = 10) -> List[Dict[str, float]]:
        """
        Find peak frequencies based on signal strength.

        Args:
            top_n: Number of top peaks to return

        Returns:
            List of dictionaries with frequency and signal strength
        """
        if self.data is None:
            raise ValueError("No data loaded. Call load_file() first.")

        structure = self.detect_data_structure()

        if not (structure['has_frequency_data'] and structure['has_signal_data']):
            raise ValueError("Data must contain both frequency and signal columns")

        freq_col = structure['frequency_column']
        signal_col = structure['signal_column']

        # Sort by signal strength descending
        sorted_data = self.data.nlargest(top_n, signal_col)

        peaks = []
        for _, row in sorted_data.iterrows():
            peaks.append({
                'frequency_mhz': float(row[freq_col]),
                'signal_strength_dbm': float(row[signal_col]),
                'rank': len(peaks) + 1
            })

        logger.info(f"Found {len(peaks)} peak frequencies")
        return peaks

    def get_frequency_band_stats(self, band_ranges: Optional[Dict[str, Tuple[float, float]]] = None) -> Dict[str, Dict]:
        """
        Get statistics for different frequency bands.

        Args:
            band_ranges: Dictionary of band names to (min, max) frequency tuples
                        If None, uses default radio bands

        Returns:
            Dictionary with statistics for each band
        """
        if self.data is None:
            raise ValueError("No data loaded. Call load_file() first.")

        structure = self.detect_data_structure()

        if not (structure['has_frequency_data'] and structure['has_signal_data']):
            raise ValueError("Data must contain both frequency and signal columns")

        # Default band ranges (in MHz)
        if band_ranges is None:
            band_ranges = {
                'FM': (87.5, 108.0),
                'VHF_LOW': (30.0, 88.0),
                'VHF_HIGH': (108.0, 174.0),
                'UHF': (300.0, 1000.0),
                'L_BAND': (1000.0, 2000.0)
            }

        freq_col = structure['frequency_column']
        signal_col = structure['signal_column']

        band_stats = {}

        for band_name, (min_freq, max_freq) in band_ranges.items():
            # Filter data for this band
            band_data = self.data[
                (self.data[freq_col] >= min_freq) &
                (self.data[freq_col] <= max_freq)
            ]

            if len(band_data) > 0:
                band_stats[band_name] = {
                    'frequency_range_mhz': (min_freq, max_freq),
                    'sample_count': len(band_data),
                    'avg_signal_dbm': float(band_data[signal_col].mean()),
                    'max_signal_dbm': float(band_data[signal_col].max()),
                    'min_signal_dbm': float(band_data[signal_col].min()),
                    'peak_frequency_mhz': float(band_data.loc[band_data[signal_col].idxmax(), freq_col])
                }
            else:
                band_stats[band_name] = {
                    'frequency_range_mhz': (min_freq, max_freq),
                    'sample_count': 0,
                    'message': 'No data in this band'
                }

        return band_stats

    def predict_optimal_frequencies(self, criteria: str = 'signal_strength', top_n: int = 5) -> List[Dict[str, Any]]:
        """
        Predict optimal frequencies based on criteria.

        Args:
            criteria: Prediction criteria ('signal_strength', 'stability', 'quality')
            top_n: Number of predictions to return

        Returns:
            List of predicted optimal frequencies with scores
        """
        if self.data is None:
            raise ValueError("No data loaded. Call load_file() first.")

        structure = self.detect_data_structure()

        if not (structure['has_frequency_data'] and structure['has_signal_data']):
            raise ValueError("Data must contain both frequency and signal columns")

        freq_col = structure['frequency_column']
        signal_col = structure['signal_column']

        predictions = []

        if criteria == 'signal_strength':
            # Simply get highest signal strengths
            top_data = self.data.nlargest(top_n, signal_col)

            for idx, (_, row) in enumerate(top_data.iterrows(), 1):
                freq = float(row[freq_col])
                signal = float(row[signal_col])

                # Calculate score (normalized 0-100)
                max_signal = float(self.data[signal_col].max())
                min_signal = float(self.data[signal_col].min())
                score = ((signal - min_signal) / (max_signal - min_signal)) * 100 if max_signal != min_signal else 100

                predictions.append({
                    'rank': idx,
                    'frequency_mhz': freq,
                    'predicted_score': round(score, 2),
                    'signal_strength_dbm': signal,
                    'criteria': criteria,
                    'reason': f'Highest signal strength in dataset ({signal:.2f} dBm)'
                })

        elif criteria == 'stability':
            # If we have timestamp data, look for stable signals
            if structure['has_timestamp_data']:
                # Group by frequency and calculate variance
                freq_groups = self.data.groupby(freq_col)[signal_col].agg(['mean', 'std', 'count'])
                freq_groups['stability_score'] = freq_groups['mean'] / (freq_groups['std'] + 1)  # Add 1 to avoid division by zero
                freq_groups = freq_groups.nlargest(top_n, 'stability_score')

                for idx, (freq, row) in enumerate(freq_groups.iterrows(), 1):
                    score = min(float(row['stability_score']) * 10, 100)  # Scale and cap at 100
                    predictions.append({
                        'rank': idx,
                        'frequency_mhz': float(freq),
                        'predicted_score': round(score, 2),
                        'signal_strength_dbm': float(row['mean']),
                        'std_dev': float(row['std']),
                        'sample_count': int(row['count']),
                        'criteria': criteria,
                        'reason': f'Most stable signal (σ={row["std"]:.2f}, μ={row["mean"]:.2f} dBm)'
                    })
            else:
                # Fallback to signal strength if no timestamp data
                logger.warning("No timestamp data for stability analysis, using signal strength")
                return self.predict_optimal_frequencies(criteria='signal_strength', top_n=top_n)

        elif criteria == 'quality':
            # If we have quality column, use it; otherwise calculate from signal/noise
            if 'quality' in structure['detected_columns']:
                quality_col = structure['detected_columns']['quality']
                top_data = self.data.nlargest(top_n, quality_col)

                for idx, (_, row) in enumerate(top_data.iterrows(), 1):
                    predictions.append({
                        'rank': idx,
                        'frequency_mhz': float(row[freq_col]),
                        'predicted_score': float(row[quality_col]),
                        'signal_strength_dbm': float(row[signal_col]),
                        'criteria': criteria,
                        'reason': f'Highest quality score in dataset'
                    })
            else:
                # Calculate quality from signal strength
                logger.info("No quality column found, calculating from signal strength")
                return self.predict_optimal_frequencies(criteria='signal_strength', top_n=top_n)

        else:
            raise ValueError(f"Unknown criteria: {criteria}. Use 'signal_strength', 'stability', or 'quality'")

        logger.info(f"Generated {len(predictions)} predictions using '{criteria}' criteria")
        return predictions

    def query_data(self, query: Dict[str, Any]) -> pd.DataFrame:
        """
        Query data based on conditions.

        Args:
            query: Dictionary with query conditions
                   e.g., {'frequency_min': 88, 'frequency_max': 108, 'signal_min': -80}

        Returns:
            Filtered DataFrame
        """
        if self.data is None:
            raise ValueError("No data loaded. Call load_file() first.")

        structure = self.detect_data_structure()
        result = self.data.copy()

        # Apply frequency filters
        if structure['has_frequency_data']:
            freq_col = structure['frequency_column']
            if 'frequency_min' in query:
                result = result[result[freq_col] >= query['frequency_min']]
            if 'frequency_max' in query:
                result = result[result[freq_col] <= query['frequency_max']]

        # Apply signal filters
        if structure['has_signal_data']:
            signal_col = structure['signal_column']
            if 'signal_min' in query:
                result = result[result[signal_col] >= query['signal_min']]
            if 'signal_max' in query:
                result = result[result[signal_col] <= query['signal_max']]

        # Apply limit
        if 'limit' in query:
            result = result.head(query['limit'])

        logger.info(f"Query returned {len(result)} rows")
        return result
