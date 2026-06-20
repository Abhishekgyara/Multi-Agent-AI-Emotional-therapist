# components/game_logic.py
"""
Interactive games for emotional learning and engagement.
"""

import random
import json
from typing import List, Dict, Tuple
import streamlit as st
import pandas as pd
from datetime import datetime

class EmotionMatchingGame:
    """
    Emotion matching game where users match emotions to descriptions.
    """
    
    def __init__(self):
        """Initialize the game with emotion-description pairs."""
        self.emotion_pairs = [
            {"emotion": "Joy", "description": "A feeling of great pleasure and happiness"},
            {"emotion": "Sadness", "description": "A feeling of sorrow or unhappiness"},
            {"emotion": "Anger", "description": "A strong feeling of annoyance or hostility"},
            {"emotion": "Fear", "description": "An unpleasant emotion caused by threat or danger"},
            {"emotion": "Trust", "description": "Firm belief in the reliability of someone or something"},
            {"emotion": "Surprise", "description": "A feeling of mild astonishment or shock"},
            {"emotion": "Disgust", "description": "A feeling of revulsion or strong disapproval"},
            {"emotion": "Anticipation", "description": "A feeling of excitement about something about to happen"},
            {"emotion": "Anxiety", "description": "A feeling of worry, nervousness, or unease"},
            {"emotion": "Gratitude", "description": "A feeling of thankfulness and appreciation"},
            {"emotion": "Hope", "description": "A feeling of expectation and desire for a particular thing"},
            {"emotion": "Loneliness", "description": "A feeling of being alone or isolated"},
            {"emotion": "Pride", "description": "A feeling of deep pleasure or satisfaction"},
            {"emotion": "Shame", "description": "A painful feeling of embarrassment or disgrace"},
            {"emotion": "Calm", "description": "A feeling of peace, tranquility, and relaxation"},
        ]
        self.score = 0
        self.total_attempts = 0
        self.correct_attempts = 0
    
    def get_random_pairs(self, num_pairs: int = 4) -> List[Dict]:
        """Get random emotion-description pairs for the game."""
        selected = random.sample(self.emotion_pairs, min(num_pairs, len(self.emotion_pairs)))
        return selected
    
    def check_match(self, emotion: str, description: str) -> bool:
        """Check if emotion matches the description."""
        self.total_attempts += 1
        for pair in self.emotion_pairs:
            if pair["emotion"] == emotion and pair["description"] == description:
                self.correct_attempts += 1
                self.score += 10
                return True
        return False
    
    def get_score(self) -> Dict:
        """Get current game statistics."""
        return {
            "score": self.score,
            "total_attempts": self.total_attempts,
            "correct_attempts": self.correct_attempts,
            "accuracy": (self.correct_attempts / self.total_attempts * 100) if self.total_attempts > 0 else 0
        }

class CalmMusicGame:
    """
    Interactive game where users create calming music patterns.
    """
    
    def __init__(self):
        """Initialize the calm music game."""
        self.notes = ["C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5"]
        self.note_colors = {
            "C4": "#FF6B6B", "D4": "#FFA94D", "E4": "#FFD93D",
            "F4": "#6BCB77", "G4": "#4D96FF", "A4": "#9B59B6",
            "B4": "#FF6B9D", "C5": "#00C9A7"
        }
        self.note_emotions = {
            "C4": "Grounding", "D4": "Stability", "E4": "Harmony",
            "F4": "Peace", "G4": "Hope", "A4": "Joy",
            "B4": "Calm", "C5": "Transcendence"
        }
        self.sequence = []
        self.is_playing = False
    
    def generate_sequence(self, length: int = 6) -> List[str]:
        """Generate a random sequence of notes."""
        self.sequence = random.choices(self.notes, k=length)
        return self.sequence
    
    def play_note(self, note: str) -> Dict:
        """Simulate playing a note."""
        return {
            "note": note,
            "color": self.note_colors.get(note, "#FFFFFF"),
            "emotion": self.note_emotions.get(note, "Unknown"),
            "timestamp": datetime.now().isoformat()
        }
    
    def create_melody(self, notes: List[str]) -> List[Dict]:
        """Create a melody from a sequence of notes."""
        melody = []
        for note in notes:
            melody.append(self.play_note(note))
        return melody
    
    def get_emotion_pattern(self, melody: List[Dict]) -> Dict:
        """Analyze emotional pattern from melody."""
        emotions = [m["emotion"] for m in melody]
        return {
            "emotions": emotions,
            "unique_emotions": list(set(emotions)),
            "pattern": " - ".join(emotions)
        }
    
    def generate_calm_melody(self, emotion: str = "Calm") -> List[Dict]:
        """Generate a calming melody based on emotion."""
        # Map emotions to note patterns
        emotion_patterns = {
            "Calm": ["C4", "G4", "E4", "G4", "C4"],
            "Peace": ["F4", "A4", "C5", "A4", "F4"],
            "Joy": ["G4", "E4", "G4", "B4", "G4"],
            "Hope": ["C4", "E4", "G4", "E4", "C4"],
            "Grounding": ["C4", "C4", "G4", "G4", "C4"],
            "Harmony": ["E4", "G4", "B4", "G4", "E4"],
        }
        
        pattern = emotion_patterns.get(emotion, emotion_patterns["Calm"])
        return self.create_melody(pattern)