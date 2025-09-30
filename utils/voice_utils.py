# Placeholder for voice_utils.py
import streamlit as st
import speech_recognition as sr
from gtts import gTTS
import requests
import io
import base64
import tempfile
import os
import time
from typing import Optional, Dict, Any
import threading
import queue
from KrishiSakhi.config import config
import pygame
import numpy as np

class VoiceUtils:
    """Voice utilities for speech recognition and text-to-speech"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = None
        self.audio_queue = queue.Queue()
        self.is_listening = False
        
        # Initialize pygame mixer for audio playback
        try:
            pygame.mixer.init()
        except Exception as e:
            st.warning(f"Audio playback may not work properly: {str(e)}")
    
    def get_microphone(self) -> Optional[sr.Microphone]:
        """Get microphone instance with error handling"""
        try:
            if self.microphone is None:
                self.microphone = sr.Microphone()
                # Adjust for ambient noise
                with self.microphone as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            return self.microphone
        except Exception as e:
            st.error(f"Microphone not available: {str(e)}")
            return None
    
    def speech_to_text(self, language: str = "en-IN", timeout: int = 5, phrase_timeout: int = 2) -> Optional[str]:
        """Convert speech to text using Google Speech Recognition"""
        microphone = self.get_microphone()
        if not microphone:
            return None
        
        try:
            # Language code mapping for Google Speech Recognition
            language_map = {
                "en": "en-IN",  # English (India)
                "hi": "hi-IN",  # Hindi
                "te": "te-IN",  # Telugu
                "ta": "ta-IN",  # Tamil
                "ml": "ml-IN",  # Malayalam
                "bn": "bn-IN",  # Bengali
                "mr": "mr-IN",  # Marathi
                "gu": "gu-IN",  # Gujarati
                "pa": "pa-IN",  # Punjabi
            }
            
            recognition_language = language_map.get(language, "en-IN")
            
            # Record audio
            with microphone as source:
                # Show listening indicator
                st.info("🎤 Listening... Please speak now!")
                
                # Listen for audio with timeout
                try:
                    audio = self.recognizer.listen(
                        source, 
                        timeout=timeout, 
                        phrase_time_limit=phrase_timeout
                    )
                except sr.WaitTimeoutError:
                    st.warning("⏰ No speech detected. Please try again.")
                    return None
            
            # Show processing indicator
            with st.spinner("🔄 Processing speech..."):
                # Recognize speech using Google Speech Recognition
                text = self.recognizer.recognize_google(audio, language=recognition_language)
                return text.strip()
                
        except sr.UnknownValueError:
            st.error("❌ Could not understand audio. Please speak clearly and try again.")
            return None
        except sr.RequestError as e:
            st.error(f"❌ Speech recognition service error: {str(e)}")
            return None
        except Exception as e:
            st.error(f"❌ Speech recognition error: {str(e)}")
            return None
    
    def text_to_speech(self, text: str, language: str = "en", slow: bool = False) -> Optional[str]:
        """Convert text to speech and return base64 encoded audio. Prefer ElevenLabs if configured."""
        try:
            if config.ELEVENLABS_API_KEY:
                try:
                    voice_id = config.ELEVENLABS_VOICE_ID
                    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
                    headers = {
                        "xi-api-key": config.ELEVENLABS_API_KEY,
                        "Accept": "audio/mpeg",
                        "Content-Type": "application/json"
                    }
                    payload = {
                        "text": text,
                        "voice_settings": {"stability": 0.5, "similarity_boost": 0.5}
                    }
                    resp = requests.post(url, headers=headers, json=payload, timeout=20)
                    resp.raise_for_status()
                    audio_bytes = resp.content
                    return base64.b64encode(audio_bytes).decode()
                except Exception as e:
                    st.warning(f"ElevenLabs TTS failed ({e}). Falling back to gTTS.")
            
            # Fallback to gTTS
            language_map = {
                "en": "en",
                "hi": "hi",
                "te": "te",
                "ta": "ta",
                "ml": "ml",  # Malayalam
                "bn": "bn",
                "mr": "mr",
                "gu": "gu",
                "pa": "pa"
            }
            tts_language = language_map.get(language, "en")
            tts = gTTS(text=text, lang=tts_language, slow=slow)
            audio_buffer = io.BytesIO()
            tts.write_to_fp(audio_buffer)
            audio_buffer.seek(0)
            audio_base64 = base64.b64encode(audio_buffer.read()).decode()
            return audio_base64
            
        except Exception as e:
            st.error(f"Text-to-speech error: {str(e)}")
            return None
    
    def play_audio_base64(self, audio_base64: str):
        """Play audio from base64 string"""
        try:
            # Decode base64 audio
            audio_data = base64.b64decode(audio_base64)
            
            # Create temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as tmp_file:
                tmp_file.write(audio_data)
                tmp_file_path = tmp_file.name
            
            # Play audio using pygame
            try:
                pygame.mixer.music.load(tmp_file_path)
                pygame.mixer.music.play()
                
                # Wait for playback to complete
                while pygame.mixer.music.get_busy():
                    time.sleep(0.1)
                    
            finally:
                # Clean up temporary file
                try:
                    os.unlink(tmp_file_path)
                except:
                    pass
                    
        except Exception as e:
            st.error(f"Audio playback error: {str(e)}")
    
    def create_audio_player(self, audio_base64: str, key: str = "audio_player") -> None:
        """Create HTML5 audio player for base64 audio"""
        try:
            audio_html = f'''
            <audio controls style="width: 100%;">
                <source src="data:audio/mp3;base64,{audio_base64}" type="audio/mp3">
                Your browser does not support the audio element.
            </audio>
            '''
            st.markdown(audio_html, unsafe_allow_html=True)
            
        except Exception as e:
            st.error(f"Audio player creation error: {str(e)}")
    
    def record_audio_continuous(self, duration: int = 10, language: str = "en-IN") -> Optional[str]:
        """Record audio continuously for specified duration"""
        microphone = self.get_microphone()
        if not microphone:
            return None
        
        try:
            full_text = []
            
            with microphone as source:
                st.info(f"🎤 Recording for {duration} seconds... Speak continuously!")
                
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                start_time = time.time()
                
                while time.time() - start_time < duration:
                    try:
                        # Listen for short phrases
                        audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=3)
                        
                        # Process in background to avoid blocking
                        try:
                            text = self.recognizer.recognize_google(audio, language=language)
                            if text.strip():
                                full_text.append(text.strip())
                                st.write(f"Heard: {text}")
                        except (sr.UnknownValueError, sr.RequestError):
                            continue  # Skip unrecognized audio
                            
                    except sr.WaitTimeoutError:
                        continue  # No speech in this interval
                
                # Combine all recognized text
                return " ".join(full_text) if full_text else None
                
        except Exception as e:
            st.error(f"Continuous recording error: {str(e)}")
            return None
    
    def show_voice_input_interface(self, language: str = "en", key: str = "voice_input") -> Optional[str]:
        """Show voice input interface with real-time feedback"""
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col1:
            if st.button("🎤 Start Recording", key=f"{key}_start"):
                st.session_state[f"{key}_recording"] = True
        
        with col2:
            recording_duration = st.slider(
                "Recording Duration (seconds)", 
                min_value=3, 
                max_value=30, 
                value=5, 
                key=f"{key}_duration"
            )
        
        with col3:
            if st.button("⏹️ Stop", key=f"{key}_stop"):
                st.session_state[f"{key}_recording"] = False
        
        # Handle recording
        if st.session_state.get(f"{key}_recording", False):
            with st.spinner("🎤 Recording... Speak now!"):
                result = self.speech_to_text(language, timeout=recording_duration)
                st.session_state[f"{key}_recording"] = False
                
                if result:
                    st.success(f"✅ Recognized: {result}")
                    return result
                else:
                    st.error("❌ No speech recognized")
        
        return None
    
    def show_tts_interface(self, text: str, language: str = "en", key: str = "tts") -> None:
        """Show text-to-speech interface"""
        if not text.strip():
            st.warning("No text to convert to speech")
            return
        
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            slow_speech = st.checkbox("🐌 Slow Speech", key=f"{key}_slow")
        
        with col2:
            if st.button("🔊 Generate Speech", key=f"{key}_generate"):
                with st.spinner("Generating speech..."):
                    audio_base64 = self.text_to_speech(text, language, slow=slow_speech)
                    
                    if audio_base64:
                        st.session_state[f"{key}_audio"] = audio_base64
                        st.success("✅ Speech generated!")
                    else:
                        st.error("❌ Failed to generate speech")
        
        with col3:
            if st.session_state.get(f"{key}_audio") and st.button("▶️ Play Audio", key=f"{key}_play"):
                self.play_audio_base64(st.session_state[f"{key}_audio"])
        
        # Show audio player if audio is available
        if st.session_state.get(f"{key}_audio"):
            st.markdown("**Generated Audio:**")
            self.create_audio_player(st.session_state[f"{key}_audio"], key=f"{key}_player")
    
    def test_voice_system(self) -> Dict[str, Any]:
        """Test voice system components"""
        results = {
            "microphone": False,
            "speech_recognition": False,
            "text_to_speech": False,
            "audio_playback": False,
            "errors": []
        }
        
        # Test microphone
        try:
            microphone = self.get_microphone()
            if microphone:
                results["microphone"] = True
            else:
                results["errors"].append("Microphone not available")
        except Exception as e:
            results["errors"].append(f"Microphone test failed: {str(e)}")
        
        # Test text-to-speech
        try:
            test_audio = self.text_to_speech("Hello, this is a test.", "en")
            if test_audio:
                results["text_to_speech"] = True
            else:
                results["errors"].append("Text-to-speech failed")
        except Exception as e:
            results["errors"].append(f"TTS test failed: {str(e)}")
        
        # Test audio playback
        try:
            pygame.mixer.get_init()
            results["audio_playback"] = True
        except Exception as e:
            results["errors"].append(f"Audio playback test failed: {str(e)}")
        
        return results
    
    def show_voice_test_page(self):
        """Show voice system testing page"""
        st.markdown("### 🎤 Voice System Test")
        
        if st.button("🧪 Run Voice System Test"):
            with st.spinner("Testing voice components..."):
                test_results = self.test_voice_system()
            
            # Show results
            st.markdown("#### Test Results:")
            
            components = [
                ("🎤 Microphone", test_results["microphone"]),
                ("🎯 Speech Recognition", test_results["speech_recognition"]),
                ("🔊 Text-to-Speech", test_results["text_to_speech"]),
                ("📢 Audio Playback", test_results["audio_playback"])
            ]
            
            for component, status in components:
                if status:
                    st.success(f"✅ {component}: Working")
                else:
                    st.error(f"❌ {component}: Failed")
            
            if test_results["errors"]:
                st.markdown("#### Errors:")
                for error in test_results["errors"]:
                    st.error(f"• {error}")
            else:
                st.success("🎉 All voice components are working properly!")
        
        # Manual testing interface
        st.markdown("---")
        st.markdown("#### Manual Voice Testing")
        
        # Test speech recognition
        st.markdown("**Speech Recognition Test:**")
        language = st.selectbox(
            "Select Language:",
            options=list(config.SUPPORTED_LANGUAGES.keys()),
            key="test_language"
        )
        language_code = config.SUPPORTED_LANGUAGES[language]
        
        recognized_text = self.show_voice_input_interface(language_code, "test_stt")
        
        if recognized_text:
            st.markdown("**Text-to-Speech Test:**")
            self.show_tts_interface(recognized_text, language_code, "test_tts")

# Global voice utilities instance
voice_utils = VoiceUtils()