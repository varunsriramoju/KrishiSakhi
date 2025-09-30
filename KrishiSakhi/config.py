import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration settings for Krishi Sakhi application"""
    
    # API Keys
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    OPENWEATHERMAP_API_KEY = os.getenv("OPENWEATHERMAP_API_KEY", "")
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
    # Optional providers
    HUGGINGFACE_API_TOKEN = os.getenv("HUGGINGFACE_API_TOKEN", "")
    HF_CHAT_MODEL_ID = os.getenv("HF_CHAT_MODEL_ID", "google/gemma-2-2b-it")
    PLANT_DISEASE_MODEL_ID = os.getenv("PLANT_DISEASE_MODEL_ID", "nateraw/plant-disease")
    ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")
    ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")
    
    # Hugging Face Inference (for crop analyzer)
    HUGGINGFACE_API_TOKEN = os.getenv("HUGGINGFACE_API_TOKEN", "")
    PLANT_DISEASE_MODEL_ID = os.getenv("PLANT_DISEASE_MODEL_ID", "")
    
    # ElevenLabs (TTS)
    ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")
    ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")
    
    # Database Configuration
    DATABASE_PATH = "database/farmers.db"
    DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATABASE_PATH}")
    
    # File Paths
    SCHEMES_DATA_PATH = "../data/schemes.json"
    REMEDIES_DATA_PATH = "../data/remedies.json"
    MODELS_PATH = "models/"
    ASSETS_PATH = "assets/"
    AUDIO_PATH = "assets/audio/"
    ICONS_PATH = "assets/icons/"
    
    # AI Model Settings
    CHATBOT_MODEL = "gpt-3.5-turbo"  # Used for OpenAI
    GROQ_CHAT_MODEL_ID = os.getenv("GROQ_CHAT_MODEL_ID", "llama-3.1-8b-instant")
    MAX_TOKENS = 1000
    TEMPERATURE = 0.7
    
    # Hugging Face Chat Model (removed - using Groq only)
    # HF_CHAT_MODEL_ID = os.getenv("HF_CHAT_MODEL_ID", "gpt2")
    
    # Supported Languages for Voice
    SUPPORTED_LANGUAGES = {
        "English": "en",
        "Hindi": "hi",
        "Telugu": "te",
        "Tamil": "ta",
        "Malayalam": "ml",
        "Bengali": "bn",
        "Marathi": "mr",
        "Gujarati": "gu",
        "Punjabi": "pa"
    }
    
    # Weather Settings
    WEATHER_UPDATE_INTERVAL = 3600  # 1 hour in seconds
    RISK_THRESHOLD_RAIN = 10  # mm
    RISK_THRESHOLD_WIND = 25  # km/h
    RISK_THRESHOLD_TEMP = 40  # celsius
    
    # Image Upload Settings
    MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
    ALLOWED_IMAGE_TYPES = ['jpg', 'jpeg', 'png', 'bmp']
    
    # Notification Settings
    NOTIFICATION_REFRESH_RATE = 300  # 5 minutes in seconds
    
    # App Settings
    APP_TITLE = "🌾 Krishi Sakhi - Your Smart Farming Assistant"
    APP_ICON = "🌾"
    PAGE_CONFIG = {
        "page_title": "Krishi Sakhi",
        "page_icon": "🌾",
        "layout": "wide",
        "initial_sidebar_state": "expanded"
    }
    
    # Default Location (can be updated by user)
    DEFAULT_LOCATION = {
        "city": "Delhi",
        "lat": 28.6139,
        "lon": 77.2090
    }
    
    @classmethod
    def validate_api_keys(cls):
        """Validate that required API keys are present"""
        missing_keys = []
        
        # Chat provider: Groq only
        if not cls.GROQ_API_KEY:
            missing_keys.append("GROQ_API_KEY")
        
        if not cls.OPENWEATHERMAP_API_KEY:
            missing_keys.append("OPENWEATHERMAP_API_KEY")
            
        return missing_keys
    
    @classmethod
    def create_directories(cls):
        """Create necessary directories if they don't exist"""
        directories = [
            "database",
            "data", 
            "assets/audio",
            "assets/icons",
            "assets/banners",
            "models/crop_disease_model"
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
    
    @classmethod
    def get_database_url(cls):
        """Get database URL with proper formatting"""
        if cls.DATABASE_URL.startswith("sqlite"):
            # Ensure database directory exists
            os.makedirs(os.path.dirname(cls.DATABASE_PATH), exist_ok=True)
        
        return cls.DATABASE_URL

# Create an instance for easy importing
config = Config()