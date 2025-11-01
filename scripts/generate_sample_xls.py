"""Generate sample XLS file with RF measurement data for testing."""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path


def generate_sample_rf_data(num_samples: int = 1000) -> pd.DataFrame:
    """
    Generate realistic sample RF measurement data.

    Args:
        num_samples: Number of data points to generate

    Returns:
        DataFrame with RF measurement data
    """
    # FM radio band: 88-108 MHz
    start_freq = 87.5
    end_freq = 108.0

    # Generate frequency sweep
    frequencies = np.linspace(start_freq, end_freq, num_samples)

    # Generate realistic signal pattern with multiple peaks
    signal_strengths = -90 + np.random.normal(0, 5, num_samples)  # Base noise floor

    # Add FM radio station peaks
    stations = [
        (89.1, -45),   # Strong station
        (92.3, -42),   # Strongest station
        (95.5, -55),   # Weak station
        (98.7, -44),   # Strong station
        (100.2, -47),  # Medium station
        (104.5, -48),  # Medium station
        (107.3, -52),  # Weak station
    ]

    for station_freq, station_power in stations:
        # Add Gaussian peak for each station
        peak = station_power * np.exp(-((frequencies - station_freq) ** 2) / (2 * 0.5 ** 2))
        # Where peak is stronger than noise, use peak
        mask = peak > signal_strengths
        signal_strengths[mask] = peak[mask]

    # Add some random interference
    for _ in range(5):
        interference_freq = np.random.uniform(start_freq, end_freq)
        interference_power = np.random.uniform(-70, -60)
        interference = interference_power * np.exp(
            -((frequencies - interference_freq) ** 2) / (2 * 0.3 ** 2)
        )
        signal_strengths = np.maximum(signal_strengths, interference)

    # Generate timestamps (simulating 1-hour scan, one sample per 3.6 seconds)
    start_time = datetime.now() - timedelta(hours=1)
    timestamps = [start_time + timedelta(seconds=i * 3.6) for i in range(num_samples)]

    # Calculate quality scores (higher for stronger signals)
    quality_scores = ((signal_strengths + 90) / 50 * 100).clip(0, 100)

    # Calculate bandwidth (varying)
    bandwidth = np.random.uniform(0.15, 0.25, num_samples)

    # Create DataFrame
    data = pd.DataFrame({
        'Frequency_MHz': frequencies,
        'Signal_Strength_dBm': signal_strengths,
        'Timestamp': timestamps,
        'Quality_Score': quality_scores,
        'Bandwidth_MHz': bandwidth,
        'SNR_dB': signal_strengths + 90,  # Assuming -90 dBm noise floor
        'Modulation': np.random.choice(['FM', 'AM', 'Unknown'], num_samples, p=[0.7, 0.2, 0.1]),
    })

    return data


def generate_multiple_band_data(num_samples_per_band: int = 500) -> pd.DataFrame:
    """
    Generate RF data across multiple frequency bands.

    Args:
        num_samples_per_band: Samples per frequency band

    Returns:
        DataFrame with multi-band RF data
    """
    bands = [
        ('FM', 87.5, 108.0),
        ('VHF_LOW', 50.0, 88.0),
        ('VHF_HIGH', 144.0, 148.0),
        ('UHF', 430.0, 440.0),
    ]

    all_data = []

    for band_name, start_freq, end_freq in bands:
        frequencies = np.linspace(start_freq, end_freq, num_samples_per_band)
        signal_strengths = -90 + np.random.normal(0, 10, num_samples_per_band)

        # Add some peaks
        num_peaks = np.random.randint(3, 8)
        for _ in range(num_peaks):
            peak_freq = np.random.uniform(start_freq, end_freq)
            peak_power = np.random.uniform(-60, -40)
            peak = peak_power * np.exp(-((frequencies - peak_freq) ** 2) / (2 * 1.0 ** 2))
            signal_strengths = np.maximum(signal_strengths, peak)

        start_time = datetime.now() - timedelta(hours=2)
        timestamps = [start_time + timedelta(seconds=i * 5) for i in range(num_samples_per_band)]

        band_data = pd.DataFrame({
            'Frequency_MHz': frequencies,
            'Signal_Strength_dBm': signal_strengths,
            'Timestamp': timestamps,
            'Band': band_name,
            'Quality_Score': ((signal_strengths + 90) / 50 * 100).clip(0, 100),
        })

        all_data.append(band_data)

    return pd.concat(all_data, ignore_index=True)


def main():
    """Generate sample XLS files."""
    # Create data directory if it doesn't exist
    data_dir = Path('data/samples')
    data_dir.mkdir(parents=True, exist_ok=True)

    print("Generating sample RF data files...")

    # Generate FM band sample
    print("1. Generating FM band sample (1000 points)...")
    fm_data = generate_sample_rf_data(num_samples=1000)
    fm_file = data_dir / 'sample_fm_scan.xlsx'
    fm_data.to_excel(fm_file, index=False, engine='openpyxl')
    print(f"   ✓ Saved to {fm_file}")

    # Generate smaller sample for quick testing
    print("2. Generating small FM sample (200 points)...")
    small_data = generate_sample_rf_data(num_samples=200)
    small_file = data_dir / 'sample_small.xlsx'
    small_data.to_excel(small_file, index=False, engine='openpyxl')
    print(f"   ✓ Saved to {small_file}")

    # Generate multi-band sample
    print("3. Generating multi-band sample...")
    multi_data = generate_multiple_band_data(num_samples_per_band=300)
    multi_file = data_dir / 'sample_multiband.xlsx'
    multi_data.to_excel(multi_file, index=False, engine='openpyxl')
    print(f"   ✓ Saved to {multi_file}")

    # Generate XLS format (older Excel format) - optional
    try:
        print("4. Generating XLS format sample...")
        xls_file = data_dir / 'sample_fm_scan.xls'
        fm_data.to_excel(xls_file, index=False, engine='xlwt')
        print(f"   ✓ Saved to {xls_file}")
    except (ImportError, ValueError) as e:
        print(f"   ⚠ Skipping XLS format (xlwt not available): {e}")

    print("\n✅ All sample files generated successfully!")
    print(f"\nGenerated files in {data_dir}:")
    for file in data_dir.glob('*.xls*'):
        print(f"  - {file.name} ({file.stat().st_size / 1024:.1f} KB)")

    # Print sample data info
    print(f"\n📊 Sample data info (FM band):")
    print(f"  Rows: {len(fm_data)}")
    print(f"  Columns: {list(fm_data.columns)}")
    print(f"  Frequency range: {fm_data['Frequency_MHz'].min():.2f} - {fm_data['Frequency_MHz'].max():.2f} MHz")
    print(f"  Signal range: {fm_data['Signal_Strength_dBm'].min():.2f} - {fm_data['Signal_Strength_dBm'].max():.2f} dBm")
    print(f"\n  Top 5 strongest signals:")
    top_signals = fm_data.nlargest(5, 'Signal_Strength_dBm')[['Frequency_MHz', 'Signal_Strength_dBm']]
    for idx, row in top_signals.iterrows():
        print(f"    {row['Frequency_MHz']:.2f} MHz: {row['Signal_Strength_dBm']:.2f} dBm")


if __name__ == '__main__':
    main()
