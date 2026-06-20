# agents/planner.py
import logging
import os
from datetime import datetime
import google.generativeai as genai
from utils.prompts import PLANNER_PROMPT

logger = logging.getLogger(__name__)

class PlannerAgent:
    def __init__(self, model_name: str = "gemini-2.5-flash"):
        try:
            api_key = os.getenv('GOOGLE_API_KEY')
            if not api_key:
                raise ValueError("GOOGLE_API_KEY not found in environment variables")
            
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(model_name)
            self.instruction = PLANNER_PROMPT
            logger.info(f"Planner Agent initialized successfully with model: {model_name}")
        except Exception as e:
            logger.error(f"Failed to initialize Planner Agent: {e}")
            raise
    
    def create_wellness_plan(self, user_message: str, emotion_data: dict = None) -> dict:
        try:
            emotions = emotion_data.get('emotions_detected', ['uncertain']) if emotion_data else ['uncertain']
            intensity = emotion_data.get('intensity', 5) if emotion_data else 5
            
            prompt = f"""{self.instruction}

User message: {user_message}
Detected emotions: {', '.join(emotions)}
Emotional intensity: {intensity}/10

Create a personalized daily wellness plan that includes:
1. Morning routine suggestions (2-3 items)
2. Daily activities for emotional wellness (3-4 items)
3. Evening wind-down practices (2-3 items)
4. Small, achievable goals (2-3 items)
5. Self-care reminders

Make it realistic, encouraging, and tailored to the user's emotional state.
Format it clearly with bullet points or numbered items."""

            response = self.model.generate_content(prompt)
            
            if response and response.text:
                response_text = response.text
                return {
                    "duration": "daily",
                    "created_at": datetime.now().isoformat(),
                    "text": response_text,
                    "actionable_steps": self._extract_steps(response_text)
                }
            else:
                return self._rule_based_plan(emotions[0] if emotions else 'uncertain')
            
        except Exception as e:
            logger.error(f"Error creating wellness plan: {e}")
            return self._rule_based_plan(emotions[0] if emotions else 'uncertain')
    
    def _rule_based_plan(self, primary_emotion: str) -> dict:
        """Fallback rule-based wellness plan."""
        plans = {
            'happy': "Start your day with gratitude. Share your happiness with others. Reflect on positive experiences.",
            'sad': "Gentle stretching. Practice self-compassion. Connect with supportive people.",
            'angry': "Grounding exercises. Physical activity to release tension. Practice patience.",
            'anxious': "Morning grounding. Break tasks into steps. Practice relaxation techniques."
        }
        
        plan_text = plans.get(primary_emotion, "Start with small steps: 5-minute walk and mindful breathing.")
        
        return {
            "duration": "daily",
            "created_at": datetime.now().isoformat(),
            "text": plan_text,
            "actionable_steps": ["5-minute walk", "Mindful breathing", "Gratitude journaling"]
        }
    
    def _extract_steps(self, text: str) -> list:
        """Extract actionable steps from plan text."""
        steps = []
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if line and (line[0].isdigit() or line[0] in ['-', '•', '*']):
                clean_line = line
                if line[0].isdigit():
                    clean_line = line.split('.', 1)[-1].strip() if '.' in line else line
                elif line[0] in ['-', '•', '*']:
                    clean_line = line[1:].strip()
                if clean_line and len(clean_line) > 10:
                    steps.append(clean_line[:150])
        return steps[:5]