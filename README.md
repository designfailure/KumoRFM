# 🛰️ KumoRFM Gradio Agent

Interaktivna Gradio aplikacija z inteligentnim agentom za upravljanje KumoRFM sistemov.

## 🎯 Opis

KumoRFM Agent je napredna chat aplikacija, ki uporabnikom omogoča naravno-jezikovno komunikacijo z KumoRFM sistemi. Agent razume slovenske ukaze in izvaja kompleksne RF operacije preko intuitivnega Gradio vmesnika.

## ✨ Funkcionalnosti

- **Konverzacijski Agent:** Inteligenten AI agent za interakcijo s KumoRFM
- **RF Monitoring:** Skeniranje in monitoring frekvenčnega spektra
- **Signal Processing:** Analiza, filtriranje in procesiranje signalov
- **Frequency Management:** Upravljanje in optimizacija frekvenc
- **Device Control:** Kontrola in konfiguracija RF naprav
- **Real-time Visualizations:** Interaktivni grafi in spektralni prikazi
- **Session Persistence:** Shranjevanje zgodovine in konteksta

## 🚀 Quick Start

### Predpogoji

- Python 3.10+
- pip
- virtualenv (priporočeno)

### Namestitev

```bash
# 1. Kloniraj repozitorij
git clone https://github.com/designfailure/KumoRFM.git
cd KumoRFM

# 2. Ustvari virtualno okolje
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ali
venv\Scripts\activate     # Windows

# 3. Namesti odvisnosti
pip install -r requirements.txt

# 4. Kopiraj in napolni .env datoteko
cp .env.example .env
# Uredi .env in dodaj API ključe

# 5. Zaženi aplikacijo
python app.py
```

Aplikacija bo dostopna na `http://localhost:7860`

## 📖 Uporaba

### Osnovni Primeri

```python
# V Gradio UI lahko uporabite:

"Skeniraj frekvence med 88 in 108 MHz"
"Prikaži status KumoRFM naprave"
"Analiziraj signal na frekvenci 92.5 MHz"
"Nastavi frekvenco na 100 MHz"
"Prikaži spektralni prikaz zadnjega skeniranja"
```

### Programska Uporaba

```python
from src.agent.kumorfm_agent import KumoRFMAgent
from src.kumo.core import KumoRFM

# Inicializacija
kumorfm = KumoRFM()
agent = KumoRFMAgent(kumorfm_core=kumorfm)

# Interakcija z agentom
response = agent.chat("Skeniraj frekvence od 100 do 200 MHz")
print(response)
```

## 🏗️ Arhitektura

```
┌─────────────┐
│  Gradio UI  │
└──────┬──────┘
       │
┌──────▼──────┐
│    Agent    │
└──────┬──────┘
       │
┌──────▼──────┐
│ KumoRFM Core│
└─────────────┘
```

Več podrobnosti v [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md)

## 📁 Struktura Projekta

```
KumoRFM/
├── src/
│   ├── agent/          # Agent logika
│   ├── kumo/           # KumoRFM core
│   ├── ui/             # Gradio UI
│   ├── tools/          # LangChain tools
│   └── utils/          # Utility funkcije
├── config/             # Konfiguracijske datoteke
├── data/               # Baza znanja, prompts
├── tests/              # Testi
├── docs/               # Dokumentacija
└── app.py              # Main entry point
```

## ⚙️ Konfiguracija

### Environment Variables

```bash
# .env
OPENAI_API_KEY=your_key_here
KUMORFM_DEVICE_PORT=/dev/ttyUSB0
GRADIO_SERVER_PORT=7860
DATABASE_URL=sqlite:///./kumorfm.db
```

### Agent Configuration

```yaml
# config/agent_config.yaml
agent:
  model: "gpt-4"
  temperature: 0.7
  max_tokens: 2000
```

## 🧪 Testing

```bash
# Zaženi vse teste
pytest

# Z coverage
pytest --cov=src tests/

# Specifični test
pytest tests/test_agent.py
```

## 📚 Dokumentacija

- [Implementacijski Načrt](IMPLEMENTATION_PLAN.md)
- [Arhitektura](docs/ARCHITECTURE.md)
- [API Reference](docs/API.md)
- [KumoRFM Mechanics](docs/KUMORFM_MECHANICS.md)
- [User Guide](docs/USER_GUIDE.md)

## 🛠️ Razvoj

### Setup Development Environment

```bash
# Namesti dev odvisnosti
pip install -r requirements-dev.txt

# Namesti pre-commit hooks
pre-commit install

# Zaženi v development mode
python app.py --dev
```

### Dodajanje Novih KumoRFM Funkcij

1. Implementiraj funkcijo v `src/kumo/`
2. Dodaj LangChain tool v `src/tools/kumorfm_tools.py`
3. Posodobi agent v `src/agent/kumorfm_agent.py`
4. Napiši teste v `tests/`

## 🤝 Contributing

1. Fork repozitorija
2. Ustvari feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit spremembe (`git commit -m 'Add AmazingFeature'`)
4. Push na branch (`git push origin feature/AmazingFeature`)
5. Odpri Pull Request

## 📋 Roadmap

- [x] Implementacijski načrt
- [ ] KumoRFM core modul
- [ ] Agent implementacija
- [ ] Gradio UI
- [ ] Database integration
- [ ] Testing suite
- [ ] Documentation
- [ ] Deployment setup

## 🐛 Known Issues

- [ ] None yet

## 📝 Changelog

### [1.0.0] - 2025-10-31
- Initial implementation plan
- Project structure defined
- Documentation created

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details

## 👥 Authors

- **designfailure** - Initial work

## 🙏 Acknowledgments

- Gradio team za odličen UI framework
- LangChain za agent framework
- OpenAI/Anthropic za LLM APIs

## 📞 Support

- **Issues:** [GitHub Issues](https://github.com/designfailure/KumoRFM/issues)
- **Discussions:** [GitHub Discussions](https://github.com/designfailure/KumoRFM/discussions)

---

**Status:** 🚧 In Development
**Version:** 1.0.0-alpha
**Last Updated:** 2025-10-31
