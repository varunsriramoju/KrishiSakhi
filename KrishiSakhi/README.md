# 🌾 KrishiSakhi - Your Smart Agricultural Assistant

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)](https://streamlit.io)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Production%20Ready-brightgreen.svg)](#)

> **Empowering farmers with AI-driven insights, multilingual support, and comprehensive agricultural guidance**

KrishiSakhi is a cutting-edge agricultural assistance platform that combines artificial intelligence, computer vision, and multilingual support to provide farmers with personalized farming advice, crop disease detection, weather forecasting, and access to government schemes.

## 🚀 Features

### 🤖 AI-Powered Chatbot
- **Multilingual Support**: English, Hindi, Telugu, Tamil, Malayalam, Bengali, Marathi, Gujarati, Punjabi
- **Voice Integration**: Speech-to-text and text-to-speech in native languages
- **Contextual Advice**: Personalized farming recommendations based on location, crops, and farm size
- **Quick Questions**: Pre-built common farming queries in multiple languages
- **Powered by GROQ**: Fast, accurate responses using advanced language models

### 🔍 Crop Disease Analyzer
- **AI-Powered Detection**: Advanced computer vision for disease identification
- **Multiple Analysis Methods**: PyTorch models, Hugging Face API, and rule-based analysis
- **Comprehensive Database**: 10+ disease types with detailed treatment options
- **Treatment Recommendations**: Organic and chemical solutions with cost estimates
- **Prevention Measures**: Proactive farming practices to avoid diseases

### 🏛️ Government Schemes Portal
- **10 Major Schemes**: PM-KISAN, PMFBY, KCC, Soil Health Card, PKVY, and more
- **Smart Filtering**: By category, eligibility, location, and keywords
- **Complete Information**: Benefits, eligibility, documents, application process
- **Direct Links**: Official websites, helplines, and application portals
- **Personalized Recommendations**: Based on farmer profile and eligibility

### 🌤️ Weather Intelligence
- **Real-time Forecasts**: Location-based weather data
- **Agricultural Alerts**: Weather-based farming risk assessments
- **Seasonal Planning**: Crop planning based on weather patterns
- **Integration**: OpenWeatherMap API for accurate data

### 📊 Activity Logger & Analytics
- **Farm Management**: Track planting, irrigation, fertilizing, harvesting
- **Cost Analysis**: Monitor expenses and ROI
- **Visual Analytics**: Charts and graphs for trend analysis
- **Crop-wise Reports**: Performance metrics by crop type
- **Calendar View**: Timeline of farming activities

### 👤 User Management
- **Secure Authentication**: User registration and login system
- **Profile Management**: Farmer details, crops, farm size, location
- **Multilingual Preferences**: Language selection and persistence
- **Data Privacy**: Secure storage of farmer information

## 🛠️ Technology Stack

### Backend
- **Python 3.8+**: Core programming language
- **Streamlit**: Web application framework
- **SQLite**: Local database for user data
- **Pandas**: Data manipulation and analysis
- **NumPy**: Numerical computing

### AI & Machine Learning
- **GROQ API**: Advanced language model for chatbot
- **PyTorch**: Deep learning framework for crop analysis
- **Hugging Face**: Pre-trained models and inference API
- **OpenCV**: Computer vision and image processing
- **Pillow**: Image manipulation

### APIs & Services
- **OpenWeatherMap**: Weather data and forecasts
- **Google TTS/STT**: Text-to-speech and speech-to-text
- **ElevenLabs**: Premium voice synthesis (optional)

### Visualization
- **Plotly**: Interactive charts and analytics
- **Streamlit Components**: Rich UI components

## 📦 Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager
- Internet connection for API services

### Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/krishisakhi.git
   cd krishisakhi
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env file with your API keys
   ```

4. **Run the application**
   ```bash
   cd KrishiSakhi
   streamlit run app.py
   ```

5. **Access the app**
   - Open your browser and go to `http://localhost:8501`

## ⚙️ Configuration

### Required API Keys

Create a `.env` file in the KrishiSakhi directory:

```env
# AI Chatbot (Required)
GROQ_API_KEY=your_groq_api_key_here
GROQ_CHAT_MODEL_ID=llama-3.1-8b-instant

# Weather Service (Required)
OPENWEATHERMAP_API_KEY=your_openweathermap_api_key_here

# Crop Analysis (Optional - enhances accuracy)
HUGGINGFACE_API_TOKEN=your_huggingface_token_here
PLANT_DISEASE_MODEL_ID=nateraw/plant-disease

# Voice Services (Optional)
ELEVENLABS_API_KEY=your_elevenlabs_api_key_here
ELEVENLABS_VOICE_ID=21m00Tcm4TlvDq8ikWAM

# Alternative AI (Optional)
OPENAI_API_KEY=your_openai_api_key_here
```

### Getting API Keys

1. **GROQ API** (Free): [https://console.groq.com/](https://console.groq.com/)
2. **OpenWeatherMap** (Free tier): [https://openweathermap.org/api](https://openweathermap.org/api)
3. **Hugging Face** (Free): [https://huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)
4. **ElevenLabs** (Optional): [https://elevenlabs.io/](https://elevenlabs.io/)

## 🗂️ Project Structure

```
KrishiSakhi_Project_Structure/
├── KrishiSakhi/                 # Main application directory
│   ├── app.py                   # Main Streamlit application
│   ├── config.py                # Configuration settings
│   ├── requirements.txt         # Python dependencies
│   └── .env                     # Environment variables
├── modules/                     # Feature modules
│   ├── auth.py                  # User authentication
│   ├── chatbot.py               # AI chatbot functionality
│   ├── crop_analyzer.py         # Crop disease detection
│   ├── weather.py               # Weather services
│   ├── logs.py                  # Activity logging
│   └── schemes.py               # Government schemes
├── utils/                       # Utility modules
│   ├── db_utils.py              # Database operations
│   ├── ui_utils.py              # UI components
│   ├── voice_utils.py           # Voice processing
│   └── translations.py          # Multilingual support
├── data/                        # Data files
│   ├── schemes.json             # Government schemes database
│   └── remedies.json            # Crop disease remedies
└── database/                    # SQLite database
    └── farmers.db               # User and activity data
```

## 🌍 Multilingual Support

KrishiSakhi supports 9 languages with complete UI translation and voice capabilities:

| Language | Code | Voice Support | UI Translation |
|----------|------|---------------|----------------|
| English | en | ✅ | ✅ |
| Hindi | hi | ✅ | ✅ |
| Telugu | te | ✅ | ✅ |
| Tamil | ta | ✅ | ✅ |
| Malayalam | ml | ✅ | ✅ |
| Bengali | bn | ✅ | ❌ |
| Marathi | mr | ✅ | ❌ |
| Gujarati | gu | ✅ | ❌ |
| Punjabi | pa | ✅ | ❌ |

## 📊 Government Schemes Database

Comprehensive database of 10 major Indian agricultural schemes:

1. **PM-KISAN** - ₹6,000/year income support
2. **PMFBY** - Crop insurance with low premiums
3. **Kisan Credit Card** - Agricultural loans up to ₹3 lakh
4. **Soil Health Card** - Free soil testing and recommendations
5. **PKVY** - Organic farming support (₹50,000/hectare)
6. **MKSP** - Women farmers empowerment
7. **PMKSY** - Irrigation subsidies up to 55%
8. **e-NAM** - Online agricultural market
9. **Kisan Rail** - 50% transportation subsidy
10. **FPO Formation** - ₹18 lakh support for farmer organizations

## 🔬 Crop Disease Detection

Advanced disease detection system supporting:

- **Healthy crops** identification
- **Bacterial blight** detection and treatment
- **Leaf spot** analysis and remedies
- **Powdery mildew** identification
- **Rust disease** detection
- **Nutrient deficiency** analysis
- **Pest damage** assessment
- **Fungal infections** identification
- **Viral diseases** detection
- **Water stress** analysis

## 🚀 Usage Examples

### Starting a Conversation
```python
# Select Malayalam language
# Ask: "വിള രോഗങ്ങൾ എങ്ങനെ തിരിച്ചറിയാം?"
# Get response in Malayalam with treatment options
```

### Analyzing Crop Disease
```python
# Upload crop image
# Get AI-powered analysis
# Receive treatment recommendations
# Access organic and chemical solutions
```

### Finding Government Schemes
```python
# Browse schemes by category
# Filter by eligibility criteria
# Get complete application guidance
# Access official links and helplines
```

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

### Development Setup

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and test thoroughly
4. Submit a pull request with detailed description

### Areas for Contribution
- Additional language support
- New crop disease models
- Enhanced weather analytics
- Mobile app development
- API integrations

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **GROQ** for providing fast AI inference
- **Hugging Face** for pre-trained models
- **OpenWeatherMap** for weather data
- **Streamlit** for the amazing web framework
- **Indian Government** for open agricultural data
- **Farming Community** for feedback and testing

## 📞 Support

- **Documentation**: [Wiki](https://github.com/yourusername/krishisakhi/wiki)
- **Issues**: [GitHub Issues](https://github.com/yourusername/krishisakhi/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/krishisakhi/discussions)
- **Email**: support@krishisakhi.com

## 🗺️ Roadmap

### Version 2.0 (Planned)
- [ ] Mobile application (React Native)
- [ ] Offline mode capabilities
- [ ] Advanced crop yield prediction
- [ ] Market price integration
- [ ] Farmer community features
- [ ] IoT sensor integration
- [ ] Blockchain for supply chain

### Version 1.5 (In Progress)
- [x] Malayalam language support
- [x] Government schemes database
- [x] Enhanced crop disease detection
- [ ] SMS/WhatsApp integration
- [ ] Progressive Web App (PWA)

---

<div align="center">

**Made with ❤️ for farmers across India**

[⭐ Star this repo](https://github.com/yourusername/krishisakhi) | [🐛 Report Bug](https://github.com/yourusername/krishisakhi/issues) | [💡 Request Feature](https://github.com/yourusername/krishisakhi/issues)

</div>
