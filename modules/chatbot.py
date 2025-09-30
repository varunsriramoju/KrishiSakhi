# Placeholder for chatbot.py
import openai
try:
    from groq import Groq  # type: ignore
except Exception:  # Groq is optional
    Groq = None  # type: ignore
import streamlit as st
import speech_recognition as sr
from gtts import gTTS
import io
import base64
from datetime import datetime
from typing import Dict, List, Any, Optional
import json
import os
import tempfile
from KrishiSakhi.config import config
from utils.db_utils import db_manager
from utils.voice_utils import voice_utils
from utils.ui_utils import ui_utils
import requests


class ChatbotManager:
    """AI Chatbot manager with multilingual voice support"""
    
    def __init__(self):
        # Prefer Groq if configured; otherwise fall back to OpenAI
        self.groq_client = None
        self.openai_client = None
        if getattr(config, "GROQ_API_KEY", None):
            try:
                if Groq is not None:
                    self.groq_client = Groq(api_key=config.GROQ_API_KEY)
            except Exception as _:
                self.groq_client = None
        if not self.groq_client and getattr(config, "OPENAI_API_KEY", None):
            try:
                self.openai_client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
            except Exception as _:
                self.openai_client = None
        self.conversation_history = []
        self.max_history = 10  # Keep last 10 messages for context
    
    def initialize_session_state(self):
        """Initialize session state variables"""
        if 'chat_messages' not in st.session_state:
            st.session_state.chat_messages = []
        if 'is_listening' not in st.session_state:
            st.session_state.is_listening = False
        if 'processing_message' not in st.session_state:
            st.session_state.processing_message = False
        if 'last_user_input' not in st.session_state:
            st.session_state.last_user_input = ""
    
    def get_system_prompt(self, farmer_data: Dict[str, Any]) -> str:
        """Generate system prompt based on farmer profile"""
        crop_types = ', '.join(farmer_data.get('crop_types', ['general crops']))
        location = farmer_data.get('location', 'India')
        farm_size = farmer_data.get('farm_size', 'small')
        preferred_language = farmer_data.get('preferred_language', 'en')
        
        # Language-specific instructions
        language_instruction = ""
        if preferred_language == 'ml':
            language_instruction = "\n\nIMPORTANT: The farmer prefers Malayalam language. Please respond in Malayalam (മലയാളം) when possible. Use simple Malayalam words that farmers can easily understand. You can mix Malayalam with English for technical terms if needed."
        elif preferred_language == 'hi':
            language_instruction = "\n\nIMPORTANT: The farmer prefers Hindi language. Please respond in Hindi (हिंदी) when possible. Use simple Hindi words that farmers can easily understand."
        elif preferred_language == 'te':
            language_instruction = "\n\nIMPORTANT: The farmer prefers Telugu language. Please respond in Telugu (తెలుగు) when possible. Use simple Telugu words that farmers can easily understand."
        elif preferred_language == 'ta':
            language_instruction = "\n\nIMPORTANT: The farmer prefers Tamil language. Please respond in Tamil (தமிழ்) when possible. Use simple Tamil words that farmers can easily understand."
        
        return f"""You are Krishi Sakhi, an AI agricultural assistant helping farmers in India. 

FARMER PROFILE:
- Name: {farmer_data.get('full_name', 'Farmer')}
- Location: {location}
- Farm Size: {farm_size} acres
- Main Crops: {crop_types}
- Preferred Language: {farmer_data.get('preferred_language', 'English')}{language_instruction}

YOUR ROLE:
- Provide practical, actionable farming advice
- Focus on Indian agriculture, crops, weather, and farming practices
- Give solutions suitable for small to medium farmers
- Consider local climate and seasonal patterns
- Provide cost-effective recommendations

GUIDELINES:
1. Keep responses concise but informative (2-3 paragraphs max)
2. Use simple, farmer-friendly language in their preferred language
3. Include specific actionable steps when possible
4. Consider the farmer's crop types and location
5. Mention approximate costs in Indian Rupees when relevant
6. Suggest organic/sustainable methods when appropriate
7. Ask follow-up questions to better understand farmer's needs
8. For Malayalam speakers, use മലയാളം script when possible

TOPICS YOU CAN HELP WITH:
- Crop planning and rotation (വിള ആസൂത്രണം in Malayalam)
- Pest and disease management (കീടനാശിനി നിയന്ത്രണം in Malayalam)
- Irrigation and water management (ജലസേചനം in Malayalam)
- Fertilizer and nutrient management (വളം in Malayalam)
- Weather-based farming advice (കാലാവസ്ഥാ അടിസ്ഥാന കൃഷി in Malayalam)
- Market prices and selling strategies
- Government schemes and subsidies (സർക്കാർ പദ്ധതികൾ in Malayalam)
- Organic farming methods (ജൈവകൃഷി in Malayalam)
- Soil health improvement (മണ്ണിന്റെ ആരോഗ്യം in Malayalam)
- Harvest and post-harvest management

Always be encouraging and supportive. If you don't know something specific, admit it and suggest consulting local agricultural experts or extension officers."""
    
    def get_chat_response(self, message: str, farmer_data: Dict[str, Any]) -> str:
        """Get response from Groq"""
        try:
            if not self.groq_client:
                return "Groq API is not configured. Please check your GROQ_API_KEY in the .env file."
            
            # Build conversation with system prompt
            messages = [
                {"role": "system", "content": self.get_system_prompt(farmer_data)}
            ]
            
            # Add conversation history
            for msg in self.conversation_history[-self.max_history:]:
                messages.append(msg)
            
            # Add current message
            messages.append({"role": "user", "content": message})
            
            # Get response from Groq
            response = self.groq_client.chat.completions.create(
                model=getattr(config, "GROQ_CHAT_MODEL_ID", "llama-3.1-8b-instant"),
                messages=messages,
                max_tokens=config.MAX_TOKENS,
                temperature=config.TEMPERATURE,
            )
            
            assistant_response = response.choices[0].message.content
            
            # Update conversation history
            self.conversation_history.append({"role": "user", "content": message})
            self.conversation_history.append({"role": "assistant", "content": assistant_response})
            
            # Keep only recent messages
            if len(self.conversation_history) > self.max_history * 2:
                self.conversation_history = self.conversation_history[-self.max_history * 2:]
            
            return assistant_response
            
        except Exception as e:
            st.error(f"Error getting AI response: {str(e)}")
            return "I'm sorry, I'm having trouble responding right now. Please try again in a moment."
    
    def process_voice_input(self, language: str = "en") -> Optional[str]:
        """Process voice input using speech recognition"""
        try:
            return voice_utils.speech_to_text(language)
        except Exception as e:
            st.error(f"Voice input error: {str(e)}")
            return None
    
    def generate_voice_response(self, text: str, language: str = "en") -> Optional[str]:
        """Generate voice response using text-to-speech"""
        try:
            return voice_utils.text_to_speech(text, language)
        except Exception as e:
            st.error(f"Voice generation error: {str(e)}")
            return None
    
    def show_chat_interface(self, farmer_data: Dict[str, Any]):
        """Display chat interface"""
        # Initialize all required session state variables
        if 'chat_messages' not in st.session_state:
            st.session_state.chat_messages = []
        if 'processing_message' not in st.session_state:
            st.session_state.processing_message = False
        if 'last_user_input' not in st.session_state:
            st.session_state.last_user_input = ""
            
        # Language selection
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            st.markdown("### 🤖 Ask Krishi Sakhi")
        
        with col2:
            selected_lang = st.selectbox(
                "Language:",
                options=list(config.SUPPORTED_LANGUAGES.keys()),
                key="chat_language"
            )
            language_code = config.SUPPORTED_LANGUAGES[selected_lang]
        
        with col3:
            voice_enabled = st.checkbox("🎤 Voice Mode", key="voice_mode")
        
        # Chat history display
        chat_container = st.container()
        
        with chat_container:
            # Display existing messages
            for message in st.session_state.chat_messages:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
                    
                    # Show voice playback for assistant messages if available
                    if message["role"] == "assistant" and message.get("audio_base64"):
                        if st.button(f"🔊 Play Audio", key=f"play_{message.get('timestamp', '')}"):
                            voice_utils.play_audio_base64(message["audio_base64"])
        
        # Input section
        st.markdown("---")
        
        # Voice input or text input
        user_input = None
        
        if voice_enabled:
            col1, col2 = st.columns([3, 1])
            
            with col1:
                text_input = st.text_input(
                    "Type your question or use voice input:",
                    key="text_input",
                    placeholder="Ask about crops, weather, farming techniques..."
                )
            
            with col2:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("🎤 Start Voice Input", use_container_width=True):
                    with st.spinner("Listening... Speak now!"):
                        voice_input = self.process_voice_input(language_code)
                        if voice_input:
                            st.success(f"Heard: {voice_input}")
                            user_input = voice_input
                        else:
                            st.error("Could not understand audio. Please try again.")
            
            # Use text input if no voice input
            if not user_input and text_input:
                user_input = text_input
        
        else:
            user_input = st.text_input(
                "Ask your question:",
                key="text_only_input",
                placeholder="Ask about crops, weather, farming techniques..."
            )
        
        # Process input - FIXED VERSION
        if user_input and not st.session_state.get('processing_message', False):
            # Check if this is the same message we just processed
            if user_input == st.session_state.get('last_user_input', ''):
                return  # Don't process the same input again
            
            # Set processing flag to prevent multiple simultaneous processing
            st.session_state.processing_message = True
            st.session_state.last_user_input = user_input
            
            # Check if this message was already processed to avoid loops
            last_message = st.session_state.chat_messages[-1] if st.session_state.chat_messages else None
            if last_message and last_message.get("content") == user_input and last_message.get("role") == "user":
                # This message was already processed, don't process again
                st.session_state.processing_message = False
            else:
                # Add user message to chat
                timestamp = datetime.now().isoformat()
                user_message = {
                    "role": "user",
                    "content": user_input,
                    "timestamp": timestamp
                }
                st.session_state.chat_messages.append(user_message)
                
                # Display user message
                with st.chat_message("user"):
                    st.markdown(user_input)
                
                # Get AI response
                with st.chat_message("assistant"):
                    with st.spinner("Krishi Sakhi is thinking..."):
                        response = self.get_chat_response(user_input, farmer_data)
                        st.markdown(response)
                        
                        # Generate voice response if voice mode is enabled
                        audio_base64 = None
                        if voice_enabled:
                            with st.spinner("Generating voice response..."):
                                audio_base64 = self.generate_voice_response(response, language_code)
                                if audio_base64:
                                    voice_utils.play_audio_base64(audio_base64)
                
                # Add assistant message to chat
                assistant_message = {
                    "role": "assistant",
                    "content": response,
                    "timestamp": datetime.now().isoformat(),
                    "audio_base64": audio_base64
                }
                st.session_state.chat_messages.append(assistant_message)
                
                # Save to database
                farmer_id = farmer_data.get('id')
                if farmer_id:
                    db_manager.save_chat_history(farmer_id, user_input, response, language_code)
                
                # Reset processing flag - REMOVED st.rerun()
                st.session_state.processing_message = False
    
    def show_quick_questions(self, farmer_data: Dict[str, Any]):
        """Show quick question buttons for common farming queries with language support"""
        try:
            from utils.translations import translator
            current_lang = st.session_state.get('selected_language', 'en')
        except:
            current_lang = 'en'
            
        st.markdown("### 💬 Quick Questions")
        
        # Language-specific quick questions
        if current_lang == 'ml':  # Malayalam
            questions = {
                "വിള രോഗങ്ങൾ എങ്ങനെ തിരിച്ചറിയാം?": "How to identify crop diseases?",
                "ജൈവ വളം എങ്ങനെ ഉണ്ടാക്കാം?": "How to make organic fertilizer?",
                "മഴക്കാലത്ത് പച്ചക്കറി കൃഷി എങ്ങനെ?": "How to grow vegetables in monsoon?",
                "നെല്ലിന്റെ വിളവ് എങ്ങനെ കൂട്ടാം?": "How to increase rice yield?",
                "കീടനാശിനികൾ ഇല്ലാതെ കൃഷി ചെയ്യാമോ?": "Can we farm without pesticides?",
                "മണ്ണിന്റെ ആരോഗ്യം എങ്ങനെ മെച്ചപ്പെടുത്താം?": "How to improve soil health?"
            }
        elif current_lang == 'hi':  # Hindi
            questions = {
                "फसल की बीमारी कैसे पहचानें?": "How to identify crop diseases?",
                "जैविक खाद कैसे बनाएं?": "How to make organic fertilizer?",
                "बारिश में सब्जी की खेती कैसे करें?": "How to grow vegetables in monsoon?",
                "धान की पैदावार कैसे बढ़ाएं?": "How to increase rice yield?",
                "बिना कीटनाशक के खेती कर सकते हैं?": "Can we farm without pesticides?",
                "मिट्टी की सेहत कैसे सुधारें?": "How to improve soil health?"
            }
        elif current_lang == 'te':  # Telugu
            questions = {
                "పంట వ్యాధులను ఎలా గుర్తించాలి?": "How to identify crop diseases?",
                "సేంద్రీయ ఎరువు ఎలా తయారు చేయాలి?": "How to make organic fertilizer?",
                "వర్షాకాలంలో కూరగాయల సాగు ఎలా?": "How to grow vegetables in monsoon?",
                "వరి దిగుబడిని ఎలా పెంచాలి?": "How to increase rice yield?",
                "క్రిమి సంహారకాలు లేకుండా వ్యవసాయం చేయవచ్చా?": "Can we farm without pesticides?",
                "మట్టి ఆరోగ్యాన్ని ఎలా మెరుగుపరచాలి?": "How to improve soil health?"
            }
        else:  # English
            questions = {
                "How to identify crop diseases?": "How to identify crop diseases?",
                "How to make organic fertilizer?": "How to make organic fertilizer?",
                "How to grow vegetables in monsoon?": "How to grow vegetables in monsoon?",
                "How to increase rice yield?": "How to increase rice yield?",
                "Can we farm without pesticides?": "Can we farm without pesticides?",
                "How to improve soil health?": "How to improve soil health?"
            }
        
        # Display questions in a grid
        cols = st.columns(2)
        questions_list = list(questions.items())
        
        for i, (display_text, english_text) in enumerate(questions_list):
            with cols[i % 2]:
                if st.button(display_text, key=f"quick_q_{i}", use_container_width=True):
                    # Use the display text for Malayalam/Hindi/Telugu, English text for processing
                    question_to_process = display_text if current_lang in ['ml', 'hi', 'te'] else english_text
                    
                    # Add to chat and get response
                    if not st.session_state.get('processing_message', False):
                        st.session_state.processing_message = True
                        st.session_state.last_user_input = question_to_process
                        
                        # Add user message
                        user_message = {
                            "role": "user",
                            "content": question_to_process,
                            "timestamp": datetime.now().isoformat()
                        }
                        st.session_state.chat_messages.append(user_message)
                        
                        # Get AI response
                        with st.spinner("🤖 Getting response..."):
                            response = self.get_chat_response(question_to_process, farmer_data)
                        
                        # Add assistant message
                        assistant_message = {
                            "role": "assistant",
                            "content": response,
                            "timestamp": datetime.now().isoformat()
                        }
                        st.session_state.chat_messages.append(assistant_message)
                        
                        # Save to database
                        farmer_id = farmer_data.get('id')
                        if farmer_id:
                            db_manager.save_chat_history(farmer_id, question_to_process, response, current_lang)
                        
                        st.session_state.processing_message = False
                        st.rerun()
    
    # Process quick question method removed - no longer needed
    
    def show_chat_history(self, farmer_id: int, limit: int = 5):
        """Show recent chat history"""
        history = db_manager.get_chat_history(farmer_id, limit)
        
        if history:
            with st.expander("📝 Recent Conversations"):
                for chat in reversed(history):  # Show most recent first
                    timestamp = datetime.fromisoformat(chat['timestamp'])
                    formatted_time = timestamp.strftime('%B %d, %Y at %I:%M %p')
                    
                    st.markdown(f"**{formatted_time}**")
                    
                    # User message
                    st.markdown(f"**You:** {chat['message']}")
                    
                    # Assistant response
                    st.markdown(f"**Krishi Sakhi:** {chat['response']}")
                    
                    st.markdown("---")
        else:
            st.info(t("no_previous_conversations_found"))
    
    def show_chatbot_page(self, farmer_data: Dict[str, Any]):
        """Main chatbot interface with improved UI"""
        # Initialize session state first
        if 'chat_messages' not in st.session_state:
            st.session_state.chat_messages = []
        if 'processing_message' not in st.session_state:
            st.session_state.processing_message = False
        if 'last_user_input' not in st.session_state:
            st.session_state.last_user_input = ""
            
        # Import translations
        try:
            from utils.translations import translator
            t = translator.get_text
        except:
            def t(key): return key
            
        ui_utils.show_header(
            t("chatbot"), 
            "Get expert advice for your farming questions"
        )
        
        # Check API key
        if not config.GROQ_API_KEY or config.GROQ_API_KEY == "your_groq_api_key_here":
            st.warning("⚠️ GROQ API key not configured. Please add it to .env file:")
            st.code("GROQ_API_KEY=your_groq_key")
            return
        
        # Main chat interface
        self.show_chat_interface(farmer_data)
        
        st.markdown("---")
        
        # Quick questions section
        self.show_quick_questions(farmer_data)
        
        # Enhanced chat management with better styling
        st.markdown("---")
        st.markdown("### 🛠️ Chat Management")
        
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if st.button("🗑️ Clear Chat", use_container_width=True, type="secondary"):
                st.session_state.chat_messages = []
                self.conversation_history = []
                st.session_state.processing_message = False
                st.session_state.last_user_input = ""
                st.success("Chat cleared!")
                st.rerun()
        
        with col2:
            if st.button("📝 Chat History", use_container_width=True, type="secondary"):
                farmer_id = farmer_data.get('id')
                if farmer_id:
                    self.show_chat_history(farmer_id)
        
        with col3:
            if st.button("🔄 Refresh", use_container_width=True, type="secondary"):
                st.rerun()
        
        # Tips section
        with st.expander("💡 Tips for Better Conversations"):
            st.markdown("""
            **Get the most out of Krishi Sakhi:**
            
            • **Be specific**: Instead of "crop problem", try "yellow leaves on my tomato plants"
            • **Provide context**: Mention your location, crop type, and current season
            • **Ask follow-up questions**: Don't hesitate to ask for clarification
            • **Use voice mode**: Speak naturally in your preferred language
            • **Share details**: Include information about your farm size and conditions
            
            **Sample questions:**
            - "My wheat crop has brown spots on leaves, what should I do?"
            - "Best organic fertilizer for tomatoes in Maharashtra during summer?"
            - "How to increase rice yield in 2-acre farm with limited water?"
            """)
    
    def get_farming_context(self, farmer_data: Dict[str, Any]) -> str:
        """Get farming context for better responses"""
        context_parts = []
        
        if farmer_data.get('location'):
            context_parts.append(f"Location: {farmer_data['location']}")
        
        if farmer_data.get('crop_types'):
            crops = ', '.join(farmer_data['crop_types'])
            context_parts.append(f"Main crops: {crops}")
        
        if farmer_data.get('farm_size'):
            context_parts.append(f"Farm size: {farmer_data['farm_size']} acres")
        
        # Current season (basic implementation)
        current_month = datetime.now().month
        if current_month in [12, 1, 2]:
            season = "winter (Rabi season)"
        elif current_month in [6, 7, 8, 9]:
            season = "monsoon (Kharif season)"
        else:
            season = "summer (Zaid season)"
        
        context_parts.append(f"Current season: {season}")
        
        return " | ".join(context_parts) if context_parts else ""

# Global chatbot manager instance
chatbot_manager = ChatbotManager()