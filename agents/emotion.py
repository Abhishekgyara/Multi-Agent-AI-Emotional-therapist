# agents/emotion.py
import logging
import re
from google.adk import Agent
from utils.prompts import EMOTION_PROMPT

logger = logging.getLogger(__name__)

class EmotionAgent:
    def __init__(self, model_name: str = "gemini-2.5-flash"):
        try:
            self.agent = Agent(
                name="emotion_analyst",
                model=model_name,
                instruction=EMOTION_PROMPT,
            )
            logger.info("Emotion Agent initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Emotion Agent: {e}")
            raise
    
    def detect_emotions(self, user_message: str) -> dict:
        try:
            # Try to use Gemini first
            prompt = f"""
            Analyze the following message and identify the primary emotions:
            
            Message: "{user_message}"
            
            Please respond with:
            1. Primary emotions detected (comma separated)
            2. Emotional intensity (1-10)
            3. Brief analysis
            
            Format your response as:
            EMOTIONS: [emotion1, emotion2]
            INTENSITY: [number]
            ANALYSIS: [brief analysis]
            """
            
            response = self.agent.run(prompt)
            
            # Extract response text
            if hasattr(response, 'content'):
                response_text = response.content
            elif isinstance(response, dict) and 'content' in response:
                response_text = response['content']
            elif isinstance(response, str):
                response_text = response
            else:
                response_text = str(response)
            
            # Parse the response
            emotions = self._parse_emotions(response_text)
            intensity = self._parse_intensity(response_text)
            
            return {
                "text": response_text,
                "emotions_detected": emotions if emotions else ["uncertain"],
                "intensity": intensity if intensity else 5
            }
            
        except Exception as e:
            logger.error(f"Error detecting emotions with Gemini: {e}")
            # Fallback to rule-based detection
            return self._rule_based_detection(user_message)
    
    def _rule_based_detection(self, user_message: str) -> dict:
        """Fallback rule-based emotion detection."""
        text_lower = user_message.lower()
        emotions = []
        
        emotion_keywords = {
            'happy': ['happy', 'glad', 'joy', 'delighted', 'pleased', 'excited', 'great', 'good', 'wonderful'],
            'sad': ['sad', 'depressed', 'unhappy', 'miserable', 'down', 'grief', 'sorrow'],
            'angry': ['angry', 'mad', 'furious', 'irritated', 'annoyed', 'frustrated'],
            'anxious': ['anxious', 'worried', 'nervous', 'stressed', 'concerned', 'uneasy'],
            'calm': ['calm', 'relaxed', 'peaceful', 'tranquil', 'serene'],
            'grateful': ['grateful', 'thankful', 'appreciative', 'blessed'],
            'hopeful': ['hopeful', 'optimistic', 'positive', 'inspired']
        }
        
        for emotion, keywords in emotion_keywords.items():
            for keyword in keywords:
                if re.search(rf"\b{re.escape(keyword)}\b", text_lower):
                    emotions.append(emotion)
                    break
        
        intensity = 5
        if any(mod in text_lower for mod in ['very', 'extremely', 'really', 'so']):
            intensity += 2
        if '!' in user_message:
            intensity += 1
        
        return {
            "text": f"I detected {', '.join(emotions) if emotions else 'no specific emotions'} in your message.",
            "emotions_detected": emotions if emotions else ["uncertain"],
            "intensity": max(1, min(10, intensity))
        }
    
    def _parse_emotions(self, text: str) -> list:
        """Parse emotions from Gemini response."""
        import re
        match = re.search(r'EMOTIONS:\s*(.+?)(?:\n|$)', text, re.IGNORECASE)
        if match:
            emotions_str = match.group(1).strip()
            # Split by comma or newline
            emotions = [e.strip().lower() for e in re.split(r'[,;\n]', emotions_str) if e.strip()]
            return emotions
        return []
    
    def _parse_intensity(self, text: str) -> int:
        """Parse intensity from Gemini response."""
        import re
        match = re.search(r'INTENSITY:\s*(\d+)', text, re.IGNORECASE)
        if match:
            try:
                return int(match.group(1))
            except:
                pass
        return 5