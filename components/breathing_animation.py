# components/breathing_animation.py
"""
Breathing exercise with interactive animation.
"""

import streamlit as st
import time
import math
from datetime import datetime
from typing import Dict, Tuple
import plotly.graph_objects as go
import numpy as np

class BreathingExercise:
    """
    Interactive breathing exercise with visual animation.
    """
    
    def __init__(self):
        """Initialize breathing exercise."""
        self.phases = [
            {"name": "Breathe In", "duration": 4, "color": "#4CAF50", "action": "inhale"},
            {"name": "Hold", "duration": 4, "color": "#FFC107", "action": "hold"},
            {"name": "Breathe Out", "duration": 4, "color": "#2196F3", "action": "exhale"},
            {"name": "Rest", "duration": 2, "color": "#9E9E9E", "action": "rest"}
        ]
        self.is_running = False
        self.current_phase = 0
        self.progress = 0
        self.circle_radius = 50
        self.breath_count = 0
        self.start_time = None
    
    def get_phase_at_time(self, elapsed_time: float) -> Tuple[int, float]:
        """
        Get the current phase and progress based on elapsed time.
        
        Args:
            elapsed_time: Time elapsed in seconds
            
        Returns:
            Tuple of (phase_index, progress)
        """
        total_duration = sum(phase["duration"] for phase in self.phases)
        cycle_time = elapsed_time % total_duration
        
        cumulative = 0
        for i, phase in enumerate(self.phases):
            cumulative += phase["duration"]
            if cycle_time <= cumulative:
                progress = (cycle_time - (cumulative - phase["duration"])) / phase["duration"]
                return i, progress
        
        return 0, 0
    
    def get_animation_data(self, elapsed_time: float) -> Dict:
        """
        Get animation data for rendering.
        
        Args:
            elapsed_time: Time elapsed in seconds
            
        Returns:
            Dictionary with animation parameters
        """
        phase_idx, progress = self.get_phase_at_time(elapsed_time)
        phase = self.phases[phase_idx]
        
        # Calculate circle scale (breathing visualization)
        if phase["action"] == "inhale":
            scale = 0.6 + (progress * 0.4)  # Expand from 0.6 to 1.0
        elif phase["action"] == "exhale":
            scale = 1.0 - (progress * 0.4)  # Contract from 1.0 to 0.6
        else:  # hold or rest
            scale = 1.0 if phase["action"] == "hold" else 0.6
        
        # Calculate radius
        radius = self.circle_radius * scale
        
        return {
            "phase": phase["name"],
            "action": phase["action"],
            "color": phase["color"],
            "progress": progress,
            "radius": radius,
            "scale": scale,
            "phase_index": phase_idx,
            "is_active": True
        }
    
    def render_animation(self, container, elapsed_time: float):
        """
        Render the breathing animation in a Streamlit container.
        """
        animation_data = self.get_animation_data(elapsed_time)
        
        with container:
            # Create columns for layout
            col1, col2, col3 = st.columns([1, 2, 1])
            
            with col2:
                # Phase indicator
                st.markdown(f"""
                    <div style='text-align: center; margin-bottom: 20px;'>
                        <h2 style='color: {animation_data["color"]};'>
                            {animation_data["phase"]}
                        </h2>
                    </div>
                """, unsafe_allow_html=True)
                
                # Animated circle using Plotly
                fig = self._create_circle_animation(animation_data)
                st.plotly_chart(fig, use_container_width=True)
                
                # Progress bar
                progress_value = self._calculate_progress(elapsed_time)
                st.progress(progress_value)
                
                # Statistics
                col_metrics1, col_metrics2, col_metrics3 = st.columns(3)
                with col_metrics1:
                    st.metric("Breaths", self.breath_count)
                with col_metrics2:
                    phase_duration = self.phases[animation_data["phase_index"]]["duration"]
                    remaining = phase_duration * (1 - animation_data["progress"])
                    st.metric("Remaining", f"{remaining:.1f}s")
                with col_metrics3:
                    st.metric("Current Phase", f"{animation_data['phase_index'] + 1}/4")
                
                # Controls
                col_control1, col_control2, col_control3 = st.columns([1, 1, 1])
                with col_control2:
                    if not self.is_running:
                        if st.button("▶️ Start Breathing", use_container_width=True):
                            self.start_exercise()
                    else:
                        if st.button("⏹️ Stop", use_container_width=True):
                            self.stop_exercise()
    
    def _create_circle_animation(self, animation_data: Dict):
        """
        Create an animated circle using Plotly.
        """
        # Create concentric circles
        fig = go.Figure()
        
        # Main breathing circle
        theta = np.linspace(0, 2*np.pi, 100)
        x = animation_data["radius"] * np.cos(theta)
        y = animation_data["radius"] * np.sin(theta)
        
        fig.add_trace(go.Scatter(
            x=x,
            y=y,
            mode='lines',
            fill='toself',
            fillcolor=animation_data["color"],
            line=dict(color=animation_data["color"], width=2),
            opacity=0.7,
            name='Breath Circle'
        ))
        
        # Add inner text
        fig.add_annotation(
            x=0, y=0,
            text=f'<b>{animation_data["phase"]}</b>',
            showarrow=False,
            font=dict(size=20, color='white'),
            bgcolor='rgba(0,0,0,0.3)',
            bordercolor='white',
            borderwidth=1
        )
        
        # Add action text
        action_text = animation_data["action"].upper()
        fig.add_annotation(
            x=0, y=-animation_data["radius"] * 0.6,
            text=action_text,
            showarrow=False,
            font=dict(size=14, color='white')
        )
        
        # Update layout
        fig.update_layout(
            showlegend=False,
            xaxis=dict(range=[-60, 60], showgrid=False, zeroline=False, visible=False),
            yaxis=dict(range=[-60, 60], showgrid=False, zeroline=False, visible=False),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            height=400,
            margin=dict(l=0, r=0, t=0, b=0)
        )
        
        return fig
    
    def _calculate_progress(self, elapsed_time: float) -> float:
        """Calculate overall progress through the exercise."""
        total_duration = sum(phase["duration"] for phase in self.phases)
        return (elapsed_time % total_duration) / total_duration
    
    def start_exercise(self):
        """Start the breathing exercise."""
        self.is_running = True
        self.start_time = datetime.now()
        self.breath_count = 0
    
    def stop_exercise(self):
        """Stop the breathing exercise."""
        self.is_running = False
        self.start_time = None
    
    def update(self):
        """Update exercise state."""
        if self.is_running and self.start_time:
            elapsed = (datetime.now() - self.start_time).total_seconds()
            total_duration = sum(phase["duration"] for phase in self.phases)
            
            # Update breath count
            self.breath_count = int(elapsed // total_duration)
            
            return elapsed
        return 0

def create_breathing_exercise():
    """
    Create and return a breathing exercise instance.
    """
    if 'breathing_exercise' not in st.session_state:
        st.session_state.breathing_exercise = BreathingExercise()
    return st.session_state.breathing_exercise