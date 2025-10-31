# 🚀 KumoRFM Gradio Agent - Implementacijski Načrt

## 📌 Pregled Projekta

**Cilj:** Razviti interaktivno Gradio aplikacijo, ki uporabnikom omogoča klepet z inteligentnim agentom, ki temelji na KumoRFM mehaniki in izvaja KumoRFM funkcije.

**Tehnološki Stack:**
- **Frontend:** Gradio (Python UI framework)
- **Agent Framework:** LangChain / Custom Agent Architecture
- **LLM Integration:** OpenAI API / Anthropic Claude / Local LLM
- **KumoRFM Core:** Python modul za KumoRFM logiko
- **Backend:** FastAPI (opcijsko za API endpoints)
- **Baza podatkov:** SQLite/PostgreSQL (za shranjevanje zgodovine)
- **Konfiguracija:** YAML/ENV datoteke

---

## 🏗️ Arhitektura Aplikacije

```
┌─────────────────────────────────────────────────────────────┐
│                    GRADIO UI/UX LAYER                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Chat Interface│  │ Config Panel │  │ Debug View   │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│                   AGENT ORCHESTRATION                       │
│  ┌──────────────────────────────────────────────────────┐  │
│  │           KumoRFM Agent Controller                   │  │
│  │  - Intent Recognition                                │  │
│  │  - Context Management                                │  │
│  │  - Response Generation                               │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│                  KUMORFM CORE LOGIC                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ RF Monitoring│  │ Data Analysis│  │ Control Ops  │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Signal Proc. │  │ Frequency Mgr│  │ Device Ctrl  │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│                  INFRASTRUCTURE                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Database   │  │    Logging   │  │    Config    │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
```

---

## 📁 Struktura Repozitorija

```
KumoRFM/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── deploy.yml
├── src/
│   ├── __init__.py
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── kumorfm_agent.py        # Glavni agent controller
│   │   ├── conversation_manager.py  # Upravljanje pogovora
│   │   ├── intent_classifier.py     # Klasifikacija namenov
│   │   └── response_generator.py    # Generiranje odgovorov
│   ├── kumo/
│   │   ├── __init__.py
│   │   ├── core.py                  # KumoRFM osnovna logika
│   │   ├── rf_monitor.py            # RF monitoring funkcije
│   │   ├── signal_processor.py      # Procesiranje signalov
│   │   ├── frequency_manager.py     # Upravljanje frekvenc
│   │   ├── device_controller.py     # Kontrola naprav
│   │   └── data_analyzer.py         # Analiza podatkov
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── gradio_app.py           # Glavni Gradio interface
│   │   ├── components.py            # UI komponente
│   │   └── themes.py                # Gradio teme
│   ├── tools/
│   │   ├── __init__.py
│   │   └── kumorfm_tools.py        # LangChain tools za KumoRFM
│   ├── models/
│   │   ├── __init__.py
│   │   ├── schemas.py               # Pydantic modeli
│   │   └── database.py              # Database modeli
│   └── utils/
│       ├── __init__.py
│       ├── config.py                # Konfiguracija
│       ├── logger.py                # Logging
│       └── validators.py            # Validacije
├── config/
│   ├── agent_config.yaml           # Agent konfiguracija
│   ├── kumorfm_config.yaml         # KumoRFM nastavitve
│   └── llm_config.yaml             # LLM nastavitve
├── data/
│   ├── knowledge_base/             # Baza znanja
│   ├── prompts/                    # System prompts
│   └── examples/                   # Primeri uporabe
├── docs/
│   ├── API.md
│   ├── ARCHITECTURE.md
│   ├── KUMORFM_MECHANICS.md
│   └── USER_GUIDE.md
├── tests/
│   ├── __init__.py
│   ├── test_agent.py
│   ├── test_kumorfm.py
│   └── test_ui.py
├── scripts/
│   ├── setup.sh
│   ├── run_dev.sh
│   └── run_prod.sh
├── .env.example
├── .gitignore
├── requirements.txt
├── setup.py
├── README.md
├── IMPLEMENTATION_PLAN.md          # Ta dokument
└── app.py                          # Main entry point
```

---

## 🔧 Komponente po Fazah

### **FAZA 1: Inicializacija Projekta (Dan 1)**

#### 1.1 Osnovna Nastavitev
- [ ] Inicializacija Git repozitorija
- [ ] Kreiranje `.gitignore`
- [ ] Nastavitev virtualnega okolja
- [ ] Kreiranje `requirements.txt`
- [ ] Osnovna struktura map

#### 1.2 Konfiguracijske Datoteke
```yaml
# config/agent_config.yaml
agent:
  name: "KumoRFM Assistant"
  version: "1.0.0"
  model: "gpt-4"
  temperature: 0.7
  max_tokens: 2000

conversation:
  max_history: 10
  context_window: 4000

kumorfm:
  enabled_features:
    - rf_monitoring
    - signal_processing
    - frequency_management
    - device_control
```

---

### **FAZA 2: KumoRFM Core Implementacija (Dan 2-3)**

#### 2.1 Osnovni KumoRFM Modul
```python
# src/kumo/core.py
class KumoRFM:
    """
    Osrednji KumoRFM sistem za upravljanje RF operacij
    """
    def __init__(self, config):
        self.config = config
        self.rf_monitor = RFMonitor()
        self.signal_processor = SignalProcessor()
        self.frequency_manager = FrequencyManager()
        self.device_controller = DeviceController()

    def execute_function(self, function_name: str, **kwargs):
        """Izvede KumoRFM funkcijo"""
        pass
```

#### 2.2 KumoRFM Funkcije
- **RF Monitoring:**
  - `scan_frequencies()` - Skeniranje frekvenc
  - `monitor_signal()` - Monitoring signala
  - `get_spectrum_data()` - Pridobitev spektralnih podatkov

- **Signal Processing:**
  - `analyze_signal()` - Analiza signala
  - `filter_signal()` - Filtriranje
  - `demodulate()` - Demodulacija

- **Frequency Management:**
  - `set_frequency()` - Nastavitev frekvence
  - `get_frequency_info()` - Info o frekvenci
  - `optimize_frequency()` - Optimizacija

- **Device Control:**
  - `connect_device()` - Povezava z napravo
  - `configure_device()` - Konfiguracija
  - `get_device_status()` - Status naprave

---

### **FAZA 3: Agent Implementacija (Dan 4-5)**

#### 3.1 KumoRFM Agent
```python
# src/agent/kumorfm_agent.py
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

class KumoRFMAgent:
    """
    Inteligentni agent za interakcijo s KumoRFM sistemom
    """
    def __init__(self, config, kumorfm_core):
        self.config = config
        self.kumorfm = kumorfm_core
        self.llm = ChatOpenAI(model=config.model)
        self.tools = self._create_tools()
        self.agent = self._create_agent()

    def _create_tools(self):
        """Kreira LangChain tools iz KumoRFM funkcij"""
        from langchain.tools import Tool

        tools = [
            Tool(
                name="scan_frequencies",
                func=self.kumorfm.rf_monitor.scan_frequencies,
                description="Skenira frekvenčni spekter"
            ),
            # ... ostali tools
        ]
        return tools

    def chat(self, message: str, history: list = None):
        """Procesira uporabnikov message"""
        response = self.agent.invoke({
            "input": message,
            "chat_history": history or []
        })
        return response["output"]
```

#### 3.2 System Prompt
```python
# data/prompts/system_prompt.txt
Ti si KumoRFM Assistant, strokovni AI agent za upravljanje in analizo RF sistemov.

TVOJE SPOSOBNOSTI:
- Monitoring RF frekvenc in signalov
- Analiza spektralnih podatkov
- Upravljanje RF naprav
- Procesiranje in filtriranje signalov
- Optimizacija frekvenc

NAVODILA:
1. Vedno najprej razumeš uporabnikov namen
2. Izbereš ustrezne KumoRFM funkcije
3. Izvršiš operacije korak za korakom
4. Predstaviš rezultate jasno in strukturirano
5. Predlagaš dodatne akcije če je potrebno

STIL KOMUNIKACIJE:
- Strokoven a prijazen
- Jasen in jedrnat
- Tehnično natančen
- Uporabi slovenske termine
```

---

### **FAZA 4: Gradio UI/UX (Dan 6-7)**

#### 4.1 Glavni Gradio Interface
```python
# src/ui/gradio_app.py
import gradio as gr
from src.agent.kumorfm_agent import KumoRFMAgent
from src.kumo.core import KumoRFM

class GradioKumoRFMApp:
    def __init__(self):
        self.kumorfm = KumoRFM()
        self.agent = KumoRFMAgent(kumorfm_core=self.kumorfm)
        self.app = self._create_interface()

    def chat_handler(self, message, history):
        """Handler za chat interakcijo"""
        response = self.agent.chat(message, history)
        return response

    def _create_interface(self):
        """Kreira Gradio interface"""
        with gr.Blocks(theme=gr.themes.Soft()) as app:
            gr.Markdown("# 🛰️ KumoRFM Agent Assistant")

            with gr.Row():
                with gr.Column(scale=2):
                    chatbot = gr.Chatbot(
                        label="KumoRFM Agent",
                        height=500,
                        show_copy_button=True
                    )
                    msg = gr.Textbox(
                        label="Vaše sporočilo",
                        placeholder="Vprašaj agenta o KumoRFM...",
                        lines=2
                    )
                    with gr.Row():
                        submit = gr.Button("Pošlji", variant="primary")
                        clear = gr.Button("Počisti")

                with gr.Column(scale=1):
                    gr.Markdown("### ⚙️ Nastavitve")
                    temperature = gr.Slider(
                        minimum=0, maximum=1, value=0.7,
                        label="Temperatura"
                    )
                    max_tokens = gr.Slider(
                        minimum=100, maximum=4000, value=2000,
                        label="Max Tokens"
                    )

                    gr.Markdown("### 📊 Status")
                    status_box = gr.JSON(label="KumoRFM Status")

                    gr.Markdown("### 🔧 Hitre Akcije")
                    scan_btn = gr.Button("Skeniraj Frekvence")
                    monitor_btn = gr.Button("Začni Monitoring")
                    status_btn = gr.Button("Prikaži Status")

            # Event handlers
            msg.submit(self.chat_handler, [msg, chatbot], [chatbot])
            submit.click(self.chat_handler, [msg, chatbot], [chatbot])
            clear.click(lambda: None, None, chatbot, queue=False)

            # Quick actions
            scan_btn.click(
                lambda: self.kumorfm.rf_monitor.scan_frequencies(),
                None,
                status_box
            )

        return app

    def launch(self, **kwargs):
        """Zažene Gradio aplikacijo"""
        self.app.launch(**kwargs)
```

#### 4.2 UI Komponente
- **Chat Interface:** Glavni klepetalni vmesnik
- **Configuration Panel:** Nastavitve agenta in LLM
- **Status Dashboard:** Real-time status KumoRFM sistema
- **Visualization Panel:** Grafi in spektralni prikazi
- **Quick Actions:** Gumbi za hitre operacije
- **History Viewer:** Pregled zgodovine pogovorov

---

### **FAZA 5: Tools & Integration (Dan 8)**

#### 5.1 LangChain Tools
```python
# src/tools/kumorfm_tools.py
from langchain.tools import BaseTool
from pydantic import BaseModel, Field

class ScanFrequenciesInput(BaseModel):
    start_freq: float = Field(description="Začetna frekvenca v MHz")
    end_freq: float = Field(description="Končna frekvenca v MHz")
    step: float = Field(default=0.1, description="Korak skeniranja v MHz")

class ScanFrequenciesTool(BaseTool):
    name = "scan_frequencies"
    description = "Skenira frekvenčni spekter v podanem območju"
    args_schema = ScanFrequenciesInput

    def _run(self, start_freq: float, end_freq: float, step: float = 0.1):
        # Implementacija
        return scan_result

    async def _arun(self, *args, **kwargs):
        raise NotImplementedError()

# Podobno za ostale tools...
```

---

### **FAZA 6: Baza Podatkov & Persistenca (Dan 9)**

#### 6.1 Database Schema
```python
# src/models/database.py
from sqlalchemy import create_engine, Column, Integer, String, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Conversation(Base):
    __tablename__ = 'conversations'

    id = Column(Integer, primary_key=True)
    session_id = Column(String, unique=True)
    created_at = Column(DateTime)
    updated_at = Column(DateTime)
    metadata = Column(JSON)

class Message(Base):
    __tablename__ = 'messages'

    id = Column(Integer, primary_key=True)
    conversation_id = Column(Integer)
    role = Column(String)  # 'user' or 'assistant'
    content = Column(String)
    timestamp = Column(DateTime)
    metadata = Column(JSON)

class KumoRFMOperation(Base):
    __tablename__ = 'operations'

    id = Column(Integer, primary_key=True)
    operation_type = Column(String)
    parameters = Column(JSON)
    result = Column(JSON)
    timestamp = Column(DateTime)
    status = Column(String)
```

---

### **FAZA 7: Testing & Dokumentacija (Dan 10)**

#### 7.1 Unit Tests
```python
# tests/test_agent.py
import pytest
from src.agent.kumorfm_agent import KumoRFMAgent

def test_agent_initialization():
    agent = KumoRFMAgent()
    assert agent is not None

def test_chat_basic():
    agent = KumoRFMAgent()
    response = agent.chat("Skeniraj frekvence od 100 do 200 MHz")
    assert "frekvenc" in response.lower()

# tests/test_kumorfm.py
def test_scan_frequencies():
    kumorfm = KumoRFM()
    result = kumorfm.rf_monitor.scan_frequencies(100, 200)
    assert result is not None
    assert "frequencies" in result
```

---

## 📦 Odvisnosti (requirements.txt)

```txt
# Core
gradio>=4.0.0
python-dotenv>=1.0.0

# LLM & Agent
langchain>=0.1.0
langchain-openai>=0.0.5
openai>=1.0.0

# Database
sqlalchemy>=2.0.0
alembic>=1.13.0

# Data Processing
numpy>=1.24.0
pandas>=2.0.0
scipy>=1.11.0

# Visualization
matplotlib>=3.7.0
plotly>=5.18.0

# API (Optional)
fastapi>=0.104.0
uvicorn>=0.24.0

# Testing
pytest>=7.4.0
pytest-asyncio>=0.21.0

# Logging
loguru>=0.7.0

# Config
pyyaml>=6.0
pydantic>=2.0.0
pydantic-settings>=2.0.0

# RF Processing (example, adjust based on actual needs)
pyrtlsdr  # If using RTL-SDR
gnuradio  # If using GNU Radio
```

---

## 🚀 Implementacijski Korak po Korak

### Teden 1: Foundation

**Dan 1-2: Projekt Setup**
1. ✅ Inicializacija Git repo
2. ✅ Kreiranje strukture map
3. ✅ Setup virtualnega okolja
4. ✅ Kreiranje config datotek
5. ✅ Pisanje README.md

**Dan 3-4: KumoRFM Core**
1. Implementacija `src/kumo/core.py`
2. RF monitoring funkcije
3. Signal processing modul
4. Frequency management
5. Device controller

**Dan 5-7: Agent Development**
1. LangChain tools kreacija
2. Agent orchestration
3. Conversation management
4. System prompts
5. Testing agenta

### Teden 2: UI & Integration

**Dan 8-10: Gradio UI**
1. Osnovna Gradio aplikacija
2. Chat interface
3. Configuration panel
4. Status dashboard
5. Visualizations

**Dan 11-12: Database & API**
1. SQLAlchemy modeli
2. Migracije
3. CRUD operacije
4. Optional: FastAPI endpoints

**Dan 13-14: Testing & Deploy**
1. Unit tests
2. Integration tests
3. Dokumentacija
4. Docker setup
5. Deployment

---

## 🔐 Konfiguracija (.env.example)

```bash
# LLM Configuration
OPENAI_API_KEY=your_openai_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here

# KumoRFM Configuration
KUMORFM_DEVICE_PORT=/dev/ttyUSB0
KUMORFM_BAUDRATE=115200
KUMORFM_TIMEOUT=1.0

# Database
DATABASE_URL=sqlite:///./kumorfm.db
# DATABASE_URL=postgresql://user:pass@localhost/kumorfm

# Gradio
GRADIO_SERVER_NAME=0.0.0.0
GRADIO_SERVER_PORT=7860
GRADIO_SHARE=false

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/kumorfm.log

# Agent
AGENT_MODEL=gpt-4
AGENT_TEMPERATURE=0.7
AGENT_MAX_TOKENS=2000
```

---

## 📊 Ključne Značilnosti

### Agent Capabilities
1. **Natural Language Understanding**
   - Razumevanje slovenskih ukazov
   - Intent classification
   - Entity extraction

2. **KumoRFM Operations**
   - Avtomatsko izvajanje RF operacij
   - Multi-step task planning
   - Error handling & recovery

3. **Context Management**
   - Ohranjanje konteksta pogovora
   - Reference na prejšnje operacije
   - Session persistence

4. **Real-time Feedback**
   - Progress updates
   - Streaming responses
   - Status notifications

### UI/UX Features
1. **Responsive Design**
   - Mobile-friendly
   - Dark/Light mode
   - Customizable layout

2. **Visualizations**
   - Spectrum analyzer charts
   - Real-time signal plots
   - Historical data graphs

3. **Quick Actions**
   - Predefined commands
   - Keyboard shortcuts
   - Batch operations

---

## 🔄 Workflow Example

```
Uporabnik: "Skeniraj frekvence med 88 in 108 MHz in poišči najmo čnejši signal"

Agent Pipeline:
1. Intent Classification → "scan_and_analyze"
2. Parameter Extraction → start=88MHz, end=108MHz, goal="strongest signal"
3. Tool Selection → [scan_frequencies, analyze_signal]
4. Execution:
   - scan_frequencies(88, 108, step=0.1)
   - analyze_signal(scan_results)
   - find_strongest(analysis_results)
5. Response Generation → "Najden najmočnejši signal na 92.5 MHz (-45 dBm)..."
6. Visualization → Show spectrum plot
```

---

## 🛡️ Best Practices

1. **Error Handling**
   - Graceful degradation
   - User-friendly error messages
   - Retry mechanisms

2. **Security**
   - API key management
   - Input validation
   - Rate limiting

3. **Performance**
   - Async operations where possible
   - Caching frequent queries
   - Lazy loading

4. **Maintainability**
   - Clean code principles
   - Type hints
   - Comprehensive documentation

---

## 📚 Dokumentacija Struktura

1. **README.md** - Osnoven pregled, quick start
2. **ARCHITECTURE.md** - Podrobna arhitektura
3. **API.md** - API reference
4. **KUMORFM_MECHANICS.md** - KumoRFM funkcionalnosti
5. **USER_GUIDE.md** - Vodič za uporabnike
6. **DEVELOPER_GUIDE.md** - Vodič za razvoj

---

## 🎯 Success Metrics

- [ ] Agent uspešno odgovarja na >90% vprašanj
- [ ] KumoRFM funkcije delujejo zanesljivo
- [ ] UI je responziven (<2s response time)
- [ ] Test coverage >80%
- [ ] Dokumentacija popolna
- [ ] Zero critical bugs

---

## 🔮 Future Enhancements

1. **Multi-modal Support**
   - Voice input/output
   - Image analysis
   - File upload

2. **Advanced Analytics**
   - Machine learning models
   - Predictive analytics
   - Anomaly detection

3. **Collaboration**
   - Multi-user support
   - Shared sessions
   - Team workspaces

4. **Integrations**
   - External APIs
   - Third-party tools
   - Export capabilities

---

## 📞 Support & Resources

- **Dokumentacija:** `/docs`
- **Issues:** GitHub Issues
- **Discord:** Community support
- **Email:** support@kumorfm.com

---

**Verzija:** 1.0.0
**Datum:** 2025-10-31
**Avtor:** Claude Code Agent
**Status:** 📋 Planning Phase
