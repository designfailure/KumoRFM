"""
LangChain Tools for KumoRFM Operations
"""

from typing import Optional, Type, Dict, Any
import json

from langchain.tools import BaseTool
from pydantic import BaseModel, Field

from ..kumo.core import KumoRFM
from ..utils.logger import app_logger as logger
from ..data.xls_processor import XLSDataProcessor
from ..data.prediction_engine import RFPredictionEngine


# Tool Input Schemas
class ScanFrequenciesInput(BaseModel):
    """Input schema for scan_frequencies tool"""

    start_freq: float = Field(description="Začetna frekvenca v MHz")
    end_freq: float = Field(description="Končna frekvenca v MHz")
    step: float = Field(default=0.1, description="Korak skeniranja v MHz")


class MonitorSignalInput(BaseModel):
    """Input schema for monitor_signal tool"""

    frequency: float = Field(description="Frekvenca za monitoring v MHz")
    duration: float = Field(default=10.0, description="Trajanje v sekundah")
    interval: float = Field(default=0.1, description="Interval vzorčenja v sekundah")


class SetFrequencyInput(BaseModel):
    """Input schema for set_frequency tool"""

    frequency: float = Field(description="Ciljna frekvenca v MHz")
    gain: Optional[float] = Field(default=None, description="Ojačitev (gain)")


class GetFrequencyInfoInput(BaseModel):
    """Input schema for get_frequency_info tool"""

    frequency: float = Field(description="Frekvenca za informacije v MHz")


class OptimizeFrequencyInput(BaseModel):
    """Input schema for optimize_frequency tool"""

    start_freq: float = Field(description="Začetna frekvenca v MHz")
    end_freq: float = Field(description="Končna frekvenca v MHz")
    criteria: str = Field(
        default="strongest",
        description="Kriterij optimizacije: strongest, clearest, least_interference",
    )


class AnalyzeSignalInput(BaseModel):
    """Input schema for analyze_signal tool"""

    signal_data: str = Field(
        description="Signalni podatki (JSON string ali 'last_scan' za zadnje skeniranje)"
    )
    sample_rate: float = Field(default=2.4e6, description="Frekvenca vzorčenja v Hz")


# XLS Analysis Tool Input Schemas
class LoadXLSFileInput(BaseModel):
    """Input schema for load_xls_file tool"""

    file_path: str = Field(description="Pot do XLS/XLSX datoteke")


class AnalyzeXLSDataInput(BaseModel):
    """Input schema for analyze_xls_data tool"""

    analysis_type: str = Field(
        default="summary",
        description="Tip analize: summary, peaks, bands, structure"
    )
    top_n: int = Field(default=10, description="Število rezultatov za peaks analizo")


class PredictFromXLSInput(BaseModel):
    """Input schema for predict_from_xls tool"""

    prediction_type: str = Field(
        description="Tip predikcije: peaks, anomalies, channels, interference, full_report"
    )
    params: str = Field(
        default="{}",
        description="Parametri predikcije kot JSON string (npr. {'top_n': 5, 'sensitivity': 0.7})"
    )


class QueryXLSDataInput(BaseModel):
    """Input schema for query_xls_data tool"""

    query_params: str = Field(
        description="Query parametri kot JSON string (npr. {'frequency_min': 88, 'frequency_max': 108})"
    )


# LangChain Tools
class ScanFrequenciesTool(BaseTool):
    """Tool za skeniranje frekvenc"""

    name: str = "scan_frequencies"
    description: str = """
    Skenira frekvenčni spekter v podanem območju in vrne signalne moči.
    Uporabi to orodje, ko uporabnik želi skenirati frekvence, preveriti spekter,
    ali najti aktivne frekvence v določenem območju.
    """
    args_schema: Type[BaseModel] = ScanFrequenciesInput

    kumorfm: KumoRFM = Field(default=None, exclude=True)

    def __init__(self, kumorfm: KumoRFM):
        super().__init__(kumorfm=kumorfm)

    def _run(self, start_freq: float, end_freq: float, step: float = 0.1) -> str:
        """Execute the scan"""
        logger.info(f"Tool: scan_frequencies({start_freq}, {end_freq}, {step})")
        result = self.kumorfm.execute_function(
            "scan_frequencies", start_freq=start_freq, end_freq=end_freq, step=step
        )

        if result["success"]:
            data = result["result"]
            peak_freq = data.get("peak_frequency", 0)
            peak_strength = data.get("peak_strength", 0)
            return (
                f"Skeniranje uspešno! Najden najmočnejši signal na {peak_freq:.2f} MHz "
                f"z močjo {peak_strength:.2f} dBm. "
                f"Skenirano {data['num_points']} točk."
            )
        else:
            return f"Napaka pri skeniranju: {result.get('error', 'Unknown error')}"


class MonitorSignalTool(BaseTool):
    """Tool za monitoring signala"""

    name: str = "monitor_signal"
    description: str = """
    Monitorira signal na določeni frekvenci skozi čas.
    Uporabi to orodje, ko uporabnik želi spremljati signal,
    preveriti stabilnost signala, ali zabeležiti časovne variacije.
    """
    args_schema: Type[BaseModel] = MonitorSignalInput

    kumorfm: KumoRFM = Field(default=None, exclude=True)

    def __init__(self, kumorfm: KumoRFM):
        super().__init__(kumorfm=kumorfm)

    def _run(
        self, frequency: float, duration: float = 10.0, interval: float = 0.1
    ) -> str:
        """Execute monitoring"""
        logger.info(f"Tool: monitor_signal({frequency}, {duration}, {interval})")
        result = self.kumorfm.execute_function(
            "monitor_signal",
            frequency=frequency,
            duration=duration,
            interval=interval,
        )

        if result["success"]:
            data = result["result"]
            stats = data.get("statistics", {})
            return (
                f"Monitoring na {frequency:.2f} MHz končan. "
                f"Povprečna moč: {stats.get('mean', 0):.2f} dBm, "
                f"Standardna deviacija: {stats.get('std', 0):.2f} dBm, "
                f"Min: {stats.get('min', 0):.2f} dBm, Max: {stats.get('max', 0):.2f} dBm"
            )
        else:
            return f"Napaka pri monitoringu: {result.get('error', 'Unknown error')}"


class SetFrequencyTool(BaseTool):
    """Tool za nastavitev frekvence"""

    name: str = "set_frequency"
    description: str = """
    Nastavi delovno frekvenco naprave.
    Uporabi to orodje, ko uporabnik želi nastaviti določeno frekvenco,
    premakniti se na drugo frekvenco, ali spremeniti trenutno frekvenco.
    """
    args_schema: Type[BaseModel] = SetFrequencyInput

    kumorfm: KumoRFM = Field(default=None, exclude=True)

    def __init__(self, kumorfm: KumoRFM):
        super().__init__(kumorfm=kumorfm)

    def _run(self, frequency: float, gain: Optional[float] = None) -> str:
        """Set frequency"""
        logger.info(f"Tool: set_frequency({frequency}, {gain})")
        result = self.kumorfm.execute_function(
            "set_frequency", frequency=frequency, gain=gain
        )

        if result["success"]:
            data = result["result"]
            return f"Frekvenca nastavljena na {data['frequency']:.2f} MHz (gain: {data['gain']:.1f})"
        else:
            return f"Napaka pri nastavljanju frekvence: {result.get('error', 'Unknown error')}"


class GetFrequencyInfoTool(BaseTool):
    """Tool za pridobitev informacij o frekvenci"""

    name: str = "get_frequency_info"
    description: str = """
    Pridobi informacije o določeni frekvenci (pas, kanal, uporaba).
    Uporabi to orodje, ko uporabnik želi informacije o frekvenci,
    preveriti kateri pas, ali dobiti tehnične podrobnosti.
    """
    args_schema: Type[BaseModel] = GetFrequencyInfoInput

    kumorfm: KumoRFM = Field(default=None, exclude=True)

    def __init__(self, kumorfm: KumoRFM):
        super().__init__(kumorfm=kumorfm)

    def _run(self, frequency: float) -> str:
        """Get frequency info"""
        logger.info(f"Tool: get_frequency_info({frequency})")
        result = self.kumorfm.execute_function("get_frequency_info", frequency=frequency)

        if result["success"]:
            data = result["result"]
            return (
                f"Frekvenca {frequency:.2f} MHz:\n"
                f"- Pas: {data['band']}\n"
                f"- Kanal: {data['channel']}\n"
                f"- Valovna dolžina: {data['wavelength_m']:.2f} m"
            )
        else:
            return f"Napaka: {result.get('error', 'Unknown error')}"


class OptimizeFrequencyTool(BaseTool):
    """Tool za optimizacijo frekvence"""

    name: str = "optimize_frequency"
    description: str = """
    Poišče optimalno frekvenco v območju glede na kriterij.
    Uporabi to orodje, ko uporabnik želi najti najboljšo frekvenco,
    optimizirati nastavitve, ali izbrati kanal z najmanj motenj.
    """
    args_schema: Type[BaseModel] = OptimizeFrequencyInput

    kumorfm: KumoRFM = Field(default=None, exclude=True)

    def __init__(self, kumorfm: KumoRFM):
        super().__init__(kumorfm=kumorfm)

    def _run(
        self, start_freq: float, end_freq: float, criteria: str = "strongest"
    ) -> str:
        """Optimize frequency"""
        logger.info(f"Tool: optimize_frequency({start_freq}, {end_freq}, {criteria})")
        result = self.kumorfm.execute_function(
            "optimize_frequency",
            start_freq=start_freq,
            end_freq=end_freq,
            criteria=criteria,
        )

        if result["success"]:
            data = result["result"]
            return (
                f"Optimalna frekvenca: {data['optimal_frequency']:.2f} MHz "
                f"(ocena: {data['score']:.1f}/100)\n"
                f"Kriterij: {criteria}"
            )
        else:
            return f"Napaka pri optimizaciji: {result.get('error', 'Unknown error')}"


class GetStatusTool(BaseTool):
    """Tool za pridobitev statusa sistema"""

    name: str = "get_system_status"
    description: str = """
    Pridobi status KumoRFM sistema in naprave.
    Uporabi to orodje, ko uporabnik želi preveriti status,
    videti ali je naprava povezana, ali dobiti splošne informacije o sistemu.
    """
    args_schema: Type[BaseModel] = BaseModel

    kumorfm: KumoRFM = Field(default=None, exclude=True)

    def __init__(self, kumorfm: KumoRFM):
        super().__init__(kumorfm=kumorfm)

    def _run(self) -> str:
        """Get system status"""
        logger.info("Tool: get_system_status()")
        status = self.kumorfm.get_status()

        connected = status.get("connected", False)
        features = status.get("features", {})

        status_text = f"KumoRFM Status:\n"
        status_text += f"- Povezava: {'✓ Povezano' if connected else '✗ Ni povezano'}\n"
        status_text += f"- Funkcionalnosti: "
        status_text += ", ".join([k for k, v in features.items() if v])

        return status_text


# XLS Analysis Tools
class LoadXLSFileTool(BaseTool):
    """Tool za nalaganje XLS/XLSX datotek"""

    name: str = "load_xls_file"
    description: str = """
    Naloži XLS ali XLSX datoteko za analizo RF podatkov.
    Uporabi to orodje, ko uporabnik želi naložiti Excel datoteko,
    uvoziti podatke iz XLS/XLSX, ali analizirati podatke iz tabele.
    """
    args_schema: Type[BaseModel] = LoadXLSFileInput

    xls_processor: XLSDataProcessor = Field(default=None, exclude=True)

    def __init__(self, xls_processor: XLSDataProcessor):
        super().__init__(xls_processor=xls_processor)

    def _run(self, file_path: str) -> str:
        """Load XLS file"""
        logger.info(f"Tool: load_xls_file({file_path})")
        try:
            result = self.xls_processor.load_file(file_path)
            metadata = result['metadata']
            return (
                f"✓ Datoteka {metadata['filename']} uspešno naložena!\n"
                f"- Vrstic: {metadata['rows']}\n"
                f"- Stolpcev: {metadata['columns']}\n"
                f"- Stolpci: {', '.join(metadata['column_names'][:5])}"
                f"{'...' if len(metadata['column_names']) > 5 else ''}\n"
                f"- Velikost: {metadata['file_size_kb']:.1f} KB"
            )
        except Exception as e:
            logger.error(f"Failed to load XLS file: {e}")
            return f"✗ Napaka pri nalaganju datoteke: {str(e)}"


class AnalyzeXLSDataTool(BaseTool):
    """Tool za analizo XLS podatkov"""

    name: str = "analyze_xls_data"
    description: str = """
    Analizira naložene XLS podatke in vrne statistiko, vrhove, ali strukturo.
    Uporabi to orodje za analizo podatkov, pridobitev statistike,
    iskanje vrhov (peaks), ali analizo frekvenčnih pasov.
    """
    args_schema: Type[BaseModel] = AnalyzeXLSDataInput

    xls_processor: XLSDataProcessor = Field(default=None, exclude=True)

    def __init__(self, xls_processor: XLSDataProcessor):
        super().__init__(xls_processor=xls_processor)

    def _run(self, analysis_type: str = "summary", top_n: int = 10) -> str:
        """Analyze XLS data"""
        logger.info(f"Tool: analyze_xls_data({analysis_type}, {top_n})")
        try:
            if analysis_type == "summary":
                summary = self.xls_processor.get_data_summary()
                result_text = f"📊 Povzetek podatkov:\n"
                result_text += f"- Skupaj vrstic: {summary['total_rows']}\n"

                if 'frequency_range' in summary:
                    fr = summary['frequency_range']
                    result_text += f"- Frekvenčno območje: {fr['min_mhz']:.2f} - {fr['max_mhz']:.2f} MHz\n"
                    result_text += f"- Razpon: {fr['range_mhz']:.2f} MHz\n"

                if 'statistics' in summary:
                    result_text += f"\n📈 Statistika:\n"
                    for col, stats in list(summary['statistics'].items())[:3]:
                        result_text += f"\n{col}:\n"
                        result_text += f"  Min: {stats['min']:.2f}, Max: {stats['max']:.2f}\n"
                        result_text += f"  Povprečje: {stats['mean']:.2f}, Mediana: {stats['median']:.2f}\n"

                return result_text

            elif analysis_type == "peaks":
                peaks = self.xls_processor.find_peak_frequencies(top_n=top_n)
                result_text = f"🔝 Top {len(peaks)} vrhov signala:\n\n"
                for peak in peaks:
                    result_text += (
                        f"{peak['rank']}. {peak['frequency_mhz']:.2f} MHz - "
                        f"{peak['signal_strength_dbm']:.2f} dBm\n"
                    )
                return result_text

            elif analysis_type == "bands":
                bands = self.xls_processor.get_frequency_band_stats()
                result_text = "📡 Statistika po frekvenčnih pasovih:\n\n"
                for band_name, stats in bands.items():
                    if stats.get('sample_count', 0) > 0:
                        result_text += f"{band_name} ({stats['frequency_range_mhz'][0]:.1f}-{stats['frequency_range_mhz'][1]:.1f} MHz):\n"
                        result_text += f"  Vzorcev: {stats['sample_count']}\n"
                        result_text += f"  Povprečje: {stats['avg_signal_dbm']:.2f} dBm\n"
                        result_text += f"  Vrh: {stats['peak_frequency_mhz']:.2f} MHz @ {stats['max_signal_dbm']:.2f} dBm\n\n"
                return result_text

            elif analysis_type == "structure":
                structure = self.xls_processor.detect_data_structure()
                result_text = "🔍 Struktura podatkov:\n"
                result_text += f"- Frekvenca: {'✓' if structure['has_frequency_data'] else '✗'}"
                if structure['frequency_column']:
                    result_text += f" ({structure['frequency_column']})\n"
                else:
                    result_text += "\n"
                result_text += f"- Signal: {'✓' if structure['has_signal_data'] else '✗'}"
                if structure['signal_column']:
                    result_text += f" ({structure['signal_column']})\n"
                else:
                    result_text += "\n"
                result_text += f"- Časovni žig: {'✓' if structure['has_timestamp_data'] else '✗'}"
                if structure['timestamp_column']:
                    result_text += f" ({structure['timestamp_column']})\n"
                else:
                    result_text += "\n"

                if structure['detected_columns']:
                    result_text += f"\nDodatni stolpci: {', '.join(structure['detected_columns'].values())}"

                return result_text

            else:
                return f"✗ Neznan tip analize: {analysis_type}"

        except Exception as e:
            logger.error(f"Failed to analyze XLS data: {e}")
            return f"✗ Napaka pri analizi: {str(e)}"


class PredictFromXLSTool(BaseTool):
    """Tool za predikcije iz XLS podatkov"""

    name: str = "predict_from_xls"
    description: str = """
    Napravite predikcije iz XLS podatkov: najdi vrhove, anomalije, optimalne kanale, motnje.
    Uporabi to orodje za napredne predikcije, iskanje optimalnih frekvenc,
    detekcijo motenj, ali celoten prediction report.
    """
    args_schema: Type[BaseModel] = PredictFromXLSInput

    xls_processor: XLSDataProcessor = Field(default=None, exclude=True)
    prediction_engine: RFPredictionEngine = Field(default=None, exclude=True)

    def __init__(self, xls_processor: XLSDataProcessor, prediction_engine: RFPredictionEngine):
        super().__init__(xls_processor=xls_processor, prediction_engine=prediction_engine)

    def _run(self, prediction_type: str, params: str = "{}") -> str:
        """Generate predictions"""
        logger.info(f"Tool: predict_from_xls({prediction_type}, {params})")
        try:
            # Parse parameters
            try:
                param_dict = json.loads(params)
            except:
                param_dict = {}

            # Prepare data for prediction engine
            prepared_data = self.xls_processor.prepare_for_analysis()

            if prepared_data['frequencies'] is None or prepared_data['signal_strengths'] is None:
                return "✗ Podatki morajo vsebovati frekvence in signalne moči za predikcijo"

            # Load data into prediction engine
            self.prediction_engine.load_data(
                prepared_data['frequencies'],
                prepared_data['signal_strengths']
            )

            # Generate prediction based on type
            if prediction_type == "peaks":
                top_n = param_dict.get('top_n', 10)
                peaks = self.prediction_engine.find_spectrum_peaks(
                    distance=param_dict.get('distance', 5),
                    prominence=param_dict.get('prominence', 3.0)
                )[:top_n]

                result_text = f"🎯 Napovedani spektralni vrhovi (top {len(peaks)}):\n\n"
                for peak in peaks:
                    result_text += (
                        f"{peak['rank']}. {peak['frequency_mhz']:.2f} MHz\n"
                        f"   Signal: {peak['signal_strength_dbm']:.2f} dBm\n"
                        f"   Prominence: {peak['prominence']:.2f}\n\n"
                    )
                return result_text

            elif prediction_type == "anomalies":
                anomalies = self.prediction_engine.detect_anomalies(
                    method=param_dict.get('method', 'zscore'),
                    threshold=param_dict.get('threshold', 3.0)
                )

                result_text = f"⚠️  Anomalije ({anomalies['method']}):\n"
                result_text += f"- Najdenih: {anomalies['anomaly_count']} ({anomalies['anomaly_rate']:.1f}%)\n\n"

                for anom in anomalies['anomalies'][:10]:
                    result_text += (
                        f"• {anom['frequency_mhz']:.2f} MHz: {anom['signal_strength_dbm']:.2f} dBm "
                        f"({anom['type']})\n"
                    )

                return result_text

            elif prediction_type == "channels":
                channels = self.prediction_engine.predict_optimal_channels(
                    channel_bandwidth=param_dict.get('bandwidth', 0.2),
                    min_separation=param_dict.get('separation', 0.5),
                    top_n=param_dict.get('top_n', 5)
                )

                result_text = f"📻 Optimalni kanali (top {len(channels)}):\n\n"
                for channel in channels:
                    result_text += (
                        f"{channel['rank']}. {channel['center_frequency_mhz']:.2f} MHz\n"
                        f"   Kvaliteta: {channel['quality_score']:.1f}/100\n"
                        f"   Signal: {channel['avg_signal_dbm']:.2f} dBm\n"
                        f"   Brez motenj: ✓\n\n"
                    )
                return result_text

            elif prediction_type == "interference":
                zones = self.prediction_engine.predict_interference_zones(
                    sensitivity=param_dict.get('sensitivity', 0.7)
                )

                result_text = f"🔴 Cone motenj ({len(zones)}):\n\n"
                for zone in zones:
                    result_text += (
                        f"• {zone['frequency_range_mhz'][0]:.2f} - {zone['frequency_range_mhz'][1]:.2f} MHz\n"
                        f"  Center: {zone['center_frequency_mhz']:.2f} MHz\n"
                        f"  Zaupanje: {zone['confidence']:.0f}%\n"
                        f"  Tip: {zone['type']}\n\n"
                    )
                return result_text

            elif prediction_type == "full_report":
                report = self.prediction_engine.generate_prediction_report()

                result_text = "📋 CELOTEN PREDICTION REPORT\n\n"

                # Dataset info
                info = report['dataset_info']
                result_text += f"📊 Podatki:\n"
                result_text += f"- Vzorcev: {info['total_samples']}\n"
                result_text += f"- Frekvence: {info['frequency_range_mhz'][0]:.2f} - {info['frequency_range_mhz'][1]:.2f} MHz\n"
                result_text += f"- Signal: {info['signal_range_dbm'][0]:.2f} - {info['signal_range_dbm'][1]:.2f} dBm\n\n"

                # Peaks
                if report.get('spectral_peaks'):
                    result_text += f"🎯 Top 5 vrhov:\n"
                    for peak in report['spectral_peaks'][:5]:
                        result_text += f"  {peak['rank']}. {peak['frequency_mhz']:.2f} MHz @ {peak['signal_strength_dbm']:.2f} dBm\n"
                    result_text += "\n"

                # Anomalies
                if report.get('anomalies'):
                    result_text += f"⚠️  Anomalije: {report['anomalies']['anomaly_count']} ({report['anomalies']['anomaly_rate']:.1f}%)\n\n"

                # Interference
                if report.get('interference_zones'):
                    result_text += f"🔴 Cone motenj: {len(report['interference_zones'])}\n\n"

                # Optimal channels
                if report.get('optimal_channels'):
                    result_text += f"📻 Optimalni kanali: {len(report['optimal_channels'])}\n"
                    for ch in report['optimal_channels'][:3]:
                        result_text += f"  {ch['rank']}. {ch['center_frequency_mhz']:.2f} MHz (kvaliteta: {ch['quality_score']:.1f})\n"

                return result_text

            else:
                return f"✗ Neznan tip predikcije: {prediction_type}"

        except Exception as e:
            logger.error(f"Failed to generate predictions: {e}")
            return f"✗ Napaka pri predikciji: {str(e)}"


class QueryXLSDataTool(BaseTool):
    """Tool za query-e nad XLS podatki"""

    name: str = "query_xls_data"
    description: str = """
    Izvedi query nad XLS podatki z filtri (frekvenca, signal, itd.).
    Uporabi to orodje za filtriranje podatkov, iskanje specifičnih frekvenc,
    ali pridobivanje podatkov v določenem območju.
    """
    args_schema: Type[BaseModel] = QueryXLSDataInput

    xls_processor: XLSDataProcessor = Field(default=None, exclude=True)

    def __init__(self, xls_processor: XLSDataProcessor):
        super().__init__(xls_processor=xls_processor)

    def _run(self, query_params: str) -> str:
        """Query XLS data"""
        logger.info(f"Tool: query_xls_data({query_params})")
        try:
            # Parse query parameters
            try:
                params = json.loads(query_params)
            except:
                return "✗ Neveljavni query parametri (pričakovan JSON)"

            # Execute query
            result = self.xls_processor.query_data(params)

            if len(result) == 0:
                return "🔍 Query ni vrnil nobenih rezultatov"

            result_text = f"🔍 Query rezultati ({len(result)} vrstic):\n\n"

            # Show first 10 rows
            for idx, row in result.head(10).iterrows():
                result_text += f"• "
                for col, val in row.items():
                    if isinstance(val, (int, float)):
                        result_text += f"{col}: {val:.2f}, "
                    else:
                        result_text += f"{col}: {val}, "
                result_text = result_text.rstrip(', ') + "\n"

            if len(result) > 10:
                result_text += f"\n... in še {len(result) - 10} vrstic"

            return result_text

        except Exception as e:
            logger.error(f"Failed to query XLS data: {e}")
            return f"✗ Napaka pri query-u: {str(e)}"


def create_kumorfm_tools(kumorfm: KumoRFM, xls_processor: Optional[XLSDataProcessor] = None, prediction_engine: Optional[RFPredictionEngine] = None):
    """
    Create all KumoRFM tools for LangChain agent

    Args:
        kumorfm: KumoRFM instance
        xls_processor: XLS data processor instance (optional)
        prediction_engine: Prediction engine instance (optional)

    Returns:
        List of LangChain tools
    """
    # Core RF tools
    tools = [
        ScanFrequenciesTool(kumorfm=kumorfm),
        MonitorSignalTool(kumorfm=kumorfm),
        SetFrequencyTool(kumorfm=kumorfm),
        GetFrequencyInfoTool(kumorfm=kumorfm),
        OptimizeFrequencyTool(kumorfm=kumorfm),
        GetStatusTool(kumorfm=kumorfm),
    ]

    # Add XLS analysis tools if processor is provided
    if xls_processor is not None:
        xls_tools = [
            LoadXLSFileTool(xls_processor=xls_processor),
            AnalyzeXLSDataTool(xls_processor=xls_processor),
            QueryXLSDataTool(xls_processor=xls_processor),
        ]
        tools.extend(xls_tools)
        logger.info(f"Added {len(xls_tools)} XLS analysis tools")

        # Add prediction tool if both processor and engine are provided
        if prediction_engine is not None:
            tools.append(PredictFromXLSTool(xls_processor=xls_processor, prediction_engine=prediction_engine))
            logger.info("Added prediction tool")

    logger.info(f"Created {len(tools)} total KumoRFM tools")
    return tools
