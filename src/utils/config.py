"""
Configuration management for KumoRFM Agent
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings

# Load environment variables
load_dotenv()


class LLMConfig(BaseSettings):
    """LLM Configuration"""

    provider: str = Field(default="openai", env="LLM_PROVIDER")
    model: str = Field(default="gpt-4o", env="LLM_MODEL")
    temperature: float = Field(default=0.7, env="LLM_TEMPERATURE")
    max_tokens: int = Field(default=2000, env="LLM_MAX_TOKENS")
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    anthropic_api_key: Optional[str] = Field(default=None, env="ANTHROPIC_API_KEY")


class KumoRFMConfig(BaseSettings):
    """KumoRFM Device Configuration"""

    device_port: str = Field(default="/dev/ttyUSB0", env="KUMORFM_DEVICE_PORT")
    baudrate: int = Field(default=115200, env="KUMORFM_BAUDRATE")
    timeout: float = Field(default=1.0, env="KUMORFM_TIMEOUT")
    min_frequency: float = Field(default=24.0, env="KUMORFM_MIN_FREQUENCY")
    max_frequency: float = Field(default=1766.0, env="KUMORFM_MAX_FREQUENCY")
    default_gain: float = Field(default=20.0, env="KUMORFM_DEFAULT_GAIN")
    auto_reconnect: bool = Field(default=True, env="KUMORFM_AUTO_RECONNECT")
    connection_retry: int = Field(default=3, env="KUMORFM_CONNECTION_RETRY")


class DatabaseConfig(BaseSettings):
    """Database Configuration"""

    url: str = Field(default="sqlite:///./data/kumorfm.db", env="DATABASE_URL")
    pool_size: int = Field(default=5, env="DB_POOL_SIZE")
    max_overflow: int = Field(default=10, env="DB_MAX_OVERFLOW")
    pool_timeout: int = Field(default=30, env="DB_POOL_TIMEOUT")


class GradioConfig(BaseSettings):
    """Gradio Server Configuration"""

    server_name: str = Field(default="0.0.0.0", env="GRADIO_SERVER_NAME")
    server_port: int = Field(default=7860, env="GRADIO_SERVER_PORT")
    share: bool = Field(default=False, env="GRADIO_SHARE")
    auth: bool = Field(default=False, env="GRADIO_AUTH")
    username: Optional[str] = Field(default=None, env="GRADIO_USERNAME")
    password: Optional[str] = Field(default=None, env="GRADIO_PASSWORD")


class AgentConfig(BaseSettings):
    """Agent Configuration"""

    name: str = Field(default="KumoRFM Assistant", env="AGENT_NAME")
    version: str = Field(default="1.0.0", env="AGENT_VERSION")
    language: str = Field(default="sl", env="AGENT_LANGUAGE")
    max_history: int = Field(default=10, env="MAX_CONVERSATION_HISTORY")
    context_window: int = Field(default=4000, env="CONTEXT_WINDOW_SIZE")
    verbose: bool = Field(default=False, env="AGENT_VERBOSE")
    streaming: bool = Field(default=True, env="AGENT_STREAMING")
    max_iterations: int = Field(default=10, env="AGENT_MAX_ITERATIONS")


class LogConfig(BaseSettings):
    """Logging Configuration"""

    level: str = Field(default="INFO", env="LOG_LEVEL")
    file: str = Field(default="logs/kumorfm.log", env="LOG_FILE")
    format: str = Field(default="json", env="LOG_FORMAT")
    rotation: str = Field(default="10 MB", env="LOG_ROTATION")
    retention: str = Field(default="30 days", env="LOG_RETENTION")
    to_console: bool = Field(default=True, env="LOG_TO_CONSOLE")
    colorize: bool = Field(default=True, env="LOG_COLORIZE")


class FeatureFlags(BaseSettings):
    """Feature Flags"""

    rf_monitoring: bool = Field(default=True, env="ENABLE_RF_MONITORING")
    signal_processing: bool = Field(default=True, env="ENABLE_SIGNAL_PROCESSING")
    frequency_management: bool = Field(
        default=True, env="ENABLE_FREQUENCY_MANAGEMENT"
    )
    device_control: bool = Field(default=True, env="ENABLE_DEVICE_CONTROL")
    visualizations: bool = Field(default=True, env="ENABLE_VISUALIZATIONS")
    history_export: bool = Field(default=True, env="ENABLE_HISTORY_EXPORT")


class PathConfig(BaseSettings):
    """Path Configuration"""

    data_dir: Path = Field(default=Path("./data"), env="DATA_DIR")
    logs_dir: Path = Field(default=Path("./logs"), env="LOGS_DIR")
    config_dir: Path = Field(default=Path("./config"), env="CONFIG_DIR")
    models_dir: Path = Field(default=Path("./models"), env="MODELS_DIR")
    knowledge_base: Path = Field(
        default=Path("./data/knowledge_base"), env="KNOWLEDGE_BASE_PATH"
    )
    prompts: Path = Field(default=Path("./data/prompts"), env="PROMPTS_PATH")


class Config:
    """Main Configuration Manager"""

    def __init__(self, config_file: Optional[str] = None):
        """
        Initialize configuration

        Args:
            config_file: Optional YAML config file path
        """
        self.llm = LLMConfig()
        self.kumorfm = KumoRFMConfig()
        self.database = DatabaseConfig()
        self.gradio = GradioConfig()
        self.agent = AgentConfig()
        self.log = LogConfig()
        self.features = FeatureFlags()
        self.paths = PathConfig()

        # Load additional config from YAML if provided
        if config_file and os.path.exists(config_file):
            self._load_yaml_config(config_file)

        # Ensure directories exist
        self._create_directories()

    def _load_yaml_config(self, config_file: str):
        """Load additional configuration from YAML file"""
        with open(config_file, "r", encoding="utf-8") as f:
            yaml_config = yaml.safe_load(f)

        # Update configs with YAML values (env vars take precedence)
        for section, values in yaml_config.items():
            if hasattr(self, section) and isinstance(values, dict):
                config_obj = getattr(self, section)
                for key, value in values.items():
                    if hasattr(config_obj, key):
                        setattr(config_obj, key, value)

    def _create_directories(self):
        """Create necessary directories"""
        for path in [
            self.paths.data_dir,
            self.paths.logs_dir,
            self.paths.config_dir,
            self.paths.models_dir,
            self.paths.knowledge_base,
            self.paths.prompts,
        ]:
            path.mkdir(parents=True, exist_ok=True)

    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary"""
        return {
            "llm": self.llm.model_dump(),
            "kumorfm": self.kumorfm.model_dump(),
            "database": self.database.model_dump(),
            "gradio": self.gradio.model_dump(),
            "agent": self.agent.model_dump(),
            "log": self.log.model_dump(),
            "features": self.features.model_dump(),
            "paths": {k: str(v) for k, v in self.paths.model_dump().items()},
        }

    def __repr__(self) -> str:
        return f"Config({self.to_dict()})"


# Global config instance
config = Config()
