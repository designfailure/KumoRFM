"""
LangChain Tools for KumoRFM Operations
"""

from typing import Optional, Type

from langchain.tools import BaseTool
from pydantic import BaseModel, Field

from ..kumo.core import KumoRFM
from ..utils.logger import app_logger as logger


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


def create_kumorfm_tools(kumorfm: KumoRFM):
    """
    Create all KumoRFM tools for LangChain agent

    Args:
        kumorfm: KumoRFM instance

    Returns:
        List of LangChain tools
    """
    tools = [
        ScanFrequenciesTool(kumorfm=kumorfm),
        MonitorSignalTool(kumorfm=kumorfm),
        SetFrequencyTool(kumorfm=kumorfm),
        GetFrequencyInfoTool(kumorfm=kumorfm),
        OptimizeFrequencyTool(kumorfm=kumorfm),
        GetStatusTool(kumorfm=kumorfm),
    ]

    logger.info(f"Created {len(tools)} KumoRFM tools")
    return tools
