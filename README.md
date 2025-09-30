# 🌾 Krishi Sakhi - Smart Farming Assistant

**Krishi Sakhi** is an AI-powered agricultural assistant designed to help farmers in India with crop management, disease detection, weather forecasting, and farming advice. The application supports multiple Indian languages and provides comprehensive farming solutions.

## ✨ Features

### 🤖 AI Assistant
- **Multilingual Chat**: Get farming advice in Hindi, Telugu, Malayalam, and English
- **Voice Support**: Speak your questions naturally
- **Expert Knowledge**: Specialized agricultural guidance for Indian farming

### 🔍 Crop Disease Analyzer
- **AI-Powered Detection**: Upload crop images for disease identification
- **Treatment Recommendations**: Get organic and chemical treatment options
- **Prevention Tips**: Learn how to prevent future crop diseases

### 🌤️ Weather Forecast
- **Real-time Weather**: Current conditions and 7-day forecasts
- **Risk Alerts**: Weather-based farming risk notifications
- **Location-based**: Customized for your farm location

### 📝 Activity Logger
- **Farm Management**: Track planting, irrigation, fertilizing activities
- **Cost Analysis**: Monitor farming expenses and profitability
- **Analytics**: Visual insights into your farming patterns

### 🏛️ Government Schemes
- **Scheme Discovery**: Find relevant agricultural subsidies
- **Eligibility Check**: Know what schemes you qualify for
- **Application Guidance**: Step-by-step application process

## 🌐 Language Support

- **English** 🇺🇸
- **Hindi (हिंदी)** 🇮🇳
- **Telugu (తెలుగు)** 🇮🇳
- **Malayalam (മലയാളം)** 🇮🇳

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Git (for cloning)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/krishi-sakhi.git
   cd krishi-sakhi
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   # or
   source .venv/bin/activate  # Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r KrishiSakhi/requirements.txt
   ```

4. **Set up environment variables**
   Create a `.env` file in the project root:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   OPENAI_API_KEY=your_openai_api_key_here
   OPENWEATHERMAP_API_KEY=your_weather_api_key_here
   HUGGINGFACE_API_TOKEN=your_huggingface_token_here
   ```

5. **Run the application**
   ```bash
   streamlit run KrishiSakhi/app.py
   ```

6. **Open in browser**
   Navigate to `http://localhost:8501`

## 📁 Project Structure

```
Krishi-Sakhi/
├── KrishiSakhi/
│   ├── app.py              # Main Streamlit application
│   ├── config.py           # Configuration settings
│   └── requirements.txt    # Python dependencies
├── modules/
│   ├── auth.py            # User authentication
│   ├── chatbot.py         # AI assistant functionality
│   ├── crop_analyzer.py   # Disease detection system
│   ├── weather.py         # Weather forecasting
│   ├── logs.py            # Activity logging
│   └── schemes.py         # Government schemes
├── utils/
│   ├── db_utils.py        # Database operations
│   ├── ui_utils.py        # UI components
│   ├── translations.py   # Multi-language support
│   └── voice_utils.py     # Voice input/output
├── data/
│   ├── remedies.json      # Disease treatment data
│   └── schemes.json       # Government schemes data
└── database/              # SQLite database files
```

## 🔧 Configuration

### API Keys Required

1. **GROQ API** - For AI chat functionality
   - Get from: [https://console.groq.com](https://console.groq.com)

2. **OpenWeatherMap API** - For weather data
   - Get from: [https://openweathermap.org/api](https://openweathermap.org/api)

3. **Hugging Face API** (Optional) - For enhanced crop analysis
   - Get from: [https://huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)

### Environment Setup

Create a `.env` file with your API keys:
```env
GROQ_API_KEY=your_groq_api_key
OPENWEATHERMAP_API_KEY=your_weather_api_key
HUGGINGFACE_API_TOKEN=your_hf_token
```

## 🎯 Usage Examples

### Chat with AI Assistant
```
User: "My tomato plants have yellow leaves, what should I do?"
AI: "Yellow leaves on tomato plants can indicate several issues..."
```

### Crop Disease Analysis
1. Upload a clear image of affected crop
2. Get AI-powered disease identification
3. Receive treatment recommendations
4. Follow prevention guidelines

### Weather-based Planning
- Check 7-day forecast before planting
- Get alerts for extreme weather conditions
- Plan irrigation based on rainfall predictions

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Indian Farmers** - For inspiring this project
- **OpenAI/GROQ** - For AI capabilities
- **Streamlit** - For the amazing web framework
- **Contributors** - For making this project better

## 📞 Support

For support, email support@krishisakhi.com or create an issue on GitHub.

## 🌟 Star History

If you find this project helpful, please consider giving it a star! ⭐

---

**Built with ❤️ for Indian farmers**

*Empowering agriculture through technology*
