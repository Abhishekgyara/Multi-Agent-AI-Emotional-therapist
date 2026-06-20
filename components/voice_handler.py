# components/voice_handler.py
"""
Voice integration for speech-to-text and text-to-speech.
"""

import streamlit as st
import speech_recognition as sr
import pyttsx3
import threading
import queue
import time
from typing import Optional, Callable

class VoiceHandler:
    """
    Handles voice input and output for the application.
    """
    
    def __init__(self):
        """Initialize voice handler."""
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.tts_engine = None
        self.is_listening = False
        self.audio_queue = queue.Queue()
        
        # Initialize TTS engine
        try:
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty('rate', 150)
            self.tts_engine.setProperty('volume', 0.9)
        except Exception as e:
            print(f"TTS initialization error: {e}")
    
    def listen_for_speech(self, timeout: int = 5) -> Optional[str]:
        """
        Listen for speech input and convert to text.
        
        Args:
            timeout: Maximum seconds to listen
            
        Returns:
            Transcribed text or None
        """
        try:
            with self.microphone as source:
                st.info("🎤 Listening... Speak now!")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                # Listen with timeout
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=10)
                
                # Recognize speech
                text = self.recognizer.recognize_google(audio)
                return text
                
        except sr.WaitTimeoutError:
            st.warning("⏰ Listening timed out. Please try again.")
            return None
        except sr.UnknownValueError:
            st.warning("🤔 Could not understand audio. Please try again.")
            return None
        except Exception as e:
            st.error(f"🎤 Error in speech recognition: {e}")
            return None
    
    def speak_text(self, text: str):
        """
        Convert text to speech.
        
        Args:
            text: Text to speak
        """
        if not self.tts_engine:
            return
        
        try:
            # Run TTS in a separate thread to avoid blocking
            def speak_thread():
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            
            thread = threading.Thread(target=speak_thread)
            thread.daemon = True
            thread.start()
            
        except Exception as e:
            print(f"TTS error: {e}")
    
    def toggle_listening(self, callback: Callable):
        """
        Toggle listening state.
        
        Args:
            callback: Function to call with transcribed text
        """
        self.is_listening = not self.is_listening
        
        if self.is_listening:
            # Start listening in background
            def listen_loop():
                while self.is_listening:
                    text = self.listen_for_speech()
                    if text:
                        callback(text)
                        break
            
            thread = threading.Thread(target=listen_loop)
            thread.daemon = True
            thread.start()
        else:
            st.info("🎤 Stopped listening")

def create_voice_interface():
    """
    Create a voice interface component for Streamlit.
    
    Returns:
        VoiceHandler instance
    """
    if 'voice_handler' not in st.session_state:
        st.session_state.voice_handler = VoiceHandler()
    
    return st.session_state.voice_handler