# agents/cbt.py
import logging
import os
import google.generativeai as genai
from utils.prompts import CBT_PROMPT

logger = logging.getLogger(__name__)

class CBTAgent:
    def __init__(self, model_name: str = "gemini-2.5-flash"):
        try:
            api_key = os.getenv('GOOGLE_API_KEY')
            if not api_key:
                raise ValueError("GOOGLE_API_KEY not found in environment variables")
            
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(model_name)
            self.instruction = CBT_PROMPT
            logger.info(f"CBT Agent initialized successfully with model: {model_name}")
        except Exception as e:
            logger.error(f"Failed to initialize CBT Agent: {e}")
            raise
    
    def suggest_cbt_intervention(self, user_message: str, emotion_data: dict = None) -> str:
        try:
            emotions = emotion_data.get('emotions_detected', ['uncertain']) if emotion_data else ['uncertain']
            intensity = emotion_data.get('intensity', 5) if emotion_data else 5
            
            prompt = f"""{self.instruction}

User message: {user_message}
Detected emotions: {', '.join(emotions)}
Emotional intensity: {intensity}/10

Please provide a CBT-based intervention that:
1. Identifies potential cognitive distortions in the user's thinking
2. Suggests healthier thinking patterns
3. Provides a practical CBT technique (thought record, evidence analysis, perspective shifting)
4. Is empathetic and supportive

Keep it warm, practical, and actionable."""

            response = self.model.generate_content(prompt)
            
            if response and response.text:
                return response.text
            else:
                return self._rule_based_cbt(user_message, emotion_data)
            
        except Exception as e:
            logger.error(f"Error providing CBT intervention: {e}")
            return self._rule_based_cbt(user_message, emotion_data)
    
    def _rule_based_cbt(self, user_message: str, emotion_data: dict = None) -> str:
        """Fallback rule-based CBT responses."""
        emotions = emotion_data.get('emotions_detected', ['uncertain']) if emotion_data else ['uncertain']
        primary_emotion = emotions[0] if emotions else 'uncertain'
        
        cbt_responses = {
            'happy': "That's wonderful! Let's practice savoring this positive emotion. What specific thoughts or actions contributed to this feeling?",
            'sad': "I notice you're feeling sad. Let's examine: What evidence supports this feeling? What evidence contradicts it?",
            'angry': "Anger is valid. Let's explore: What need is being crossed? How can you express this constructively?",
            'anxious': "Anxiety often comes from catastrophic thinking. What's the worst that could happen? How likely is it?",
            'calm': "It's great you're feeling calm. What contributes to this? How can you carry this forward?",
            'uncertain': "Let's do a thought record: What thoughts are present? What alternatives might be helpful?"
        }
        
        return cbt_responses.get(primary_emotion, cbt_responses['uncertain'])