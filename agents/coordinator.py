# agents/coordinator.py
import logging
import os
from typing import Dict, Any, List
import google.generativeai as genai
from utils.prompts import COORDINATOR_PROMPT

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CoordinatorAgent:
    def __init__(self, model_name: str = "gemini-2.5-flash"):
        try:
            # Configure Gemini
            api_key = os.getenv('GOOGLE_API_KEY')
            if not api_key:
                raise ValueError("GOOGLE_API_KEY not found in environment variables")
            
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(model_name)
            
            # Store the system instruction
            self.instruction = COORDINATOR_PROMPT
            logger.info(f"Coordinator Agent initialized successfully with model: {model_name}")
        except Exception as e:
            logger.error(f"Failed to initialize Coordinator Agent: {e}")
            raise
    
    def process_user_message(self, user_message: str, context: Dict[str, Any] = None) -> str:
        try:
            # Build the full prompt with context
            prompt = f"""{self.instruction}

User message: {user_message}

Context from specialized agents:
- Emotion Analysis: {context.get('emotion', {}).get('text', 'Not available') if context else 'Not available'}
- CBT Suggestions: {context.get('cbt', 'Not available') if context else 'Not available'}
- Mindfulness Practice: {context.get('mindfulness', 'Not available') if context else 'Not available'}
- Wellness Plan: {context.get('plan', {}).get('text', 'Not available') if context else 'Not available'}

Please provide a warm, empathetic, and comprehensive therapeutic response that:
1. Acknowledges the user's emotions
2. Incorporates the CBT suggestions
3. Includes the mindfulness practice
4. References the wellness plan
5. Is supportive and encouraging

Your response should be a single, coherent message."""

            # Generate response using Gemini
            response = self.model.generate_content(prompt)
            
            if response and response.text:
                return response.text
            else:
                return f"I hear you saying: '{user_message}'. I'm here to support you. How are you feeling about this?"
                
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            return f"I hear you saying: '{user_message}'. I'm here to support you. How are you feeling about this?"