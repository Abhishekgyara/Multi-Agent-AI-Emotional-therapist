# agents/mindfulness.py
import logging
import os
import google.generativeai as genai
from utils.prompts import MINDFULNESS_PROMPT

logger = logging.getLogger(__name__)

class MindfulnessAgent:
    def __init__(self, model_name: str = "gemini-2.5-flash"):
        try:
            api_key = os.getenv('GOOGLE_API_KEY')
            if not api_key:
                raise ValueError("GOOGLE_API_KEY not found in environment variables")
            
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(model_name)
            self.instruction = MINDFULNESS_PROMPT
            logger.info(f"Mindfulness Agent initialized successfully with model: {model_name}")
        except Exception as e:
            logger.error(f"Failed to initialize Mindfulness Agent: {e}")
            raise
    
    def recommend_practice(self, user_message: str, emotion_type: str = None) -> str:
        try:
            prompt = f"""{self.instruction}

User message: {user_message}
Detected emotion: {emotion_type if emotion_type else 'general'}

Please recommend a mindfulness practice that:
1. Is appropriate for the user's emotional state
2. Takes 1-3 minutes to complete
3. Can be done anywhere
4. Includes clear step-by-step instructions
5. Is gentle and encouraging

Provide a specific, actionable practice."""

            response = self.model.generate_content(prompt)
            
            if response and response.text:
                return response.text
            else:
                return self._rule_based_mindfulness(emotion_type)
            
        except Exception as e:
            logger.error(f"Error recommending mindfulness practice: {e}")
            return self._rule_based_mindfulness(emotion_type)
    
    def _rule_based_mindfulness(self, emotion_type: str = None) -> str:
        """Fallback rule-based mindfulness practices."""
        practices = {
            'anxious': "Grounding Exercise (5-4-3-2-1): Notice 5 things you see, 4 you touch, 3 you hear, 2 you smell, 1 you taste.",
            'angry': "Body Scan: Notice where anger lives in your body. Breathe into those areas.",
            'sad': "Loving-Kindness: Repeat 'May I be safe, healthy, happy, and free from suffering.'",
            'stress': "4-7-8 Breathing: In for 4, hold for 7, out for 8. Repeat 4 times.",
            'calm': "Mindful Moment: Appreciate the calm. Notice your breath. Set a positive intention."
        }
        
        if emotion_type:
            emotion_lower = emotion_type.lower()
            for key in practices.keys():
                if key in emotion_lower:
                    return practices[key]
        
        return practices['stress']