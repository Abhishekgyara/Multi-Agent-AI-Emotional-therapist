# app.py
"""
Multi-Agent Emotional Therapist - Main Application
Enhanced with all requested features.
"""

import os
import logging
import streamlit as st
from dotenv import load_dotenv
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import pandas as pd
import time

# Import agents and components
from agents.coordinator import CoordinatorAgent
from agents.emotion import EmotionAgent
from agents.cbt import CBTAgent
from agents.mindfulness import MindfulnessAgent
from agents.planner import PlannerAgent
from utils.session_manager import SessionManager
from components.voice_handler import VoiceHandler, create_voice_interface
from components.export_handler import PDFExporter
from components.game_logic import EmotionMatchingGame, CalmMusicGame
from components.breathing_animation import BreathingExercise, create_breathing_exercise

# Load environment variables
load_dotenv()

# Set page configuration
st.set_page_config(
    page_title="🧠 Multi Agent AI Emotional Therapist",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    /* General styles */
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    
    .main-header {
        font-size: 2.5rem;
        color: #2E7D32;
        text-align: center;
        margin-bottom: 1rem;
        animation: fadeIn 1s;
    }
    
    .sub-header {
        font-size: 1.2rem;
        color: #555;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    /* Chat styles */
    .chat-container {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        max-height: 500px;
        overflow-y: auto;
    }
    
    .chat-message {
        padding: 0.8rem 1rem;
        border-radius: 10px;
        margin-bottom: 0.8rem;
        animation: slideIn 0.3s;
    }
    
    .user-message {
        background: #E3F2FD;
        border-left: 4px solid #1976D2;
        margin-left: 2rem;
    }
    
    .assistant-message {
        background: #E8F5E9;
        border-left: 4px solid #4CAF50;
        margin-right: 2rem;
    }
    
    /* Animations */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(-10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    @keyframes slideIn {
        from { opacity: 0; transform: translateX(-20px); }
        to { opacity: 1; transform: translateX(0); }
    }
    
    /* Breathing animation container */
    .breathing-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 15px;
        padding: 2rem;
        margin: 1rem 0;
    }

    .scroll-nav {
        display: flex;
        justify-content: center;
        gap: 0.75rem;
        margin: 1rem 0;
        flex-wrap: wrap;
    }

    .scroll-nav a {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        padding: 0.65rem 1rem;
        border-radius: 999px;
        background: #4CAF50;
        color: white;
        text-decoration: none;
        font-weight: 600;
        box-shadow: 0 4px 10px rgba(0,0,0,0.12);
        transition: background 0.2s ease;
    }

    .scroll-nav a:hover {
        background: #388E3C;
    }

    .scroll-anchor {
        display: block;
        position: relative;
        top: -120px;
        visibility: hidden;
    }
    
    /* Game styles */
    .game-card {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        transition: transform 0.3s;
        cursor: pointer;
    }
    
    .game-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 6px 12px rgba(0,0,0,0.15);
    }
    
    .game-title {
        font-size: 1.3rem;
        font-weight: bold;
        color: #2E7D32;
        margin-bottom: 0.5rem;
    }
    
    /* Music notes animation */
    @keyframes float {
        0% { transform: translateY(0px) rotate(0deg); }
        50% { transform: translateY(-20px) rotate(10deg); }
        100% { transform: translateY(0px) rotate(0deg); }
    }
    
    .music-note {
        display: inline-block;
        animation: float 2s ease-in-out infinite;
        font-size: 2rem;
        margin: 0 0.5rem;
        cursor: pointer;
        transition: transform 0.3s;
    }
    
    .music-note:hover {
        transform: scale(1.3);
    }
    
    /* Responsive design */
    @media (max-width: 768px) {
        .main-header {
            font-size: 1.8rem;
        }
        
        .chat-message {
            padding: 0.5rem;
            margin-left: 0.5rem;
            margin-right: 0.5rem;
        }
        
        .user-message {
            margin-left: 0.5rem;
        }
        
        .assistant-message {
            margin-right: 0.5rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'session_manager' not in st.session_state:
    st.session_state.session_manager = SessionManager()

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False

if 'current_user' not in st.session_state:
    st.session_state.current_user = None

if 'chat_messages' not in st.session_state:
    st.session_state.chat_messages = []

if 'emotion_history' not in st.session_state:
    st.session_state.emotion_history = []

if 'game_scores' not in st.session_state:
    st.session_state.game_scores = {}

if 'voice_enabled' not in st.session_state:
    st.session_state.voice_enabled = True

# Initialize agents
@st.cache_resource
def initialize_agents():
    """Initialize all therapy agents."""
    try:
        if not os.getenv('GOOGLE_API_KEY'):
            st.error("⚠️ Please set your GOOGLE_API_KEY in the .env file")
            st.stop()
        
        coordinator = CoordinatorAgent()
        emotion = EmotionAgent()
        cbt = CBTAgent()
        mindfulness = MindfulnessAgent()
        planner = PlannerAgent()
        
        return coordinator, emotion, cbt, mindfulness, planner
    except Exception as e:
        st.error(f"Error initializing agents: {e}")
        st.stop()

# Login/Registration page
def login_page():
    """Display login and registration interface."""
    st.markdown("<h1 class='main-header'>🧠 Multi Agent AI Emotional Therapist</h1>", unsafe_allow_html=True)
    st.markdown("<p class='sub-header'>Your AI-powered emotional wellness companion</p>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("### Welcome! Please login or register")
        
        tab1, tab2 = st.tabs(["Login", "Register"])
        
        with tab1:
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submit = st.form_submit_button("Login")
                
                if submit:
                    if username and password:
                        # In production, use proper authentication
                        # For demo, check if user exists in session manager
                        if st.session_state.session_manager.login_user(username):
                            st.session_state.logged_in = True
                            st.session_state.current_user = username
                            st.session_state.chat_messages = st.session_state.session_manager.get_chat_history()
                            st.rerun()
                        else:
                            st.error("User not found. Please register.")
                    else:
                        st.warning("Please enter username and password.")
        
        with tab2:
            with st.form("register_form"):
                username = st.text_input("Choose Username")
                password = st.text_input("Create Password", type="password")
                confirm_password = st.text_input("Confirm Password", type="password")
                submit = st.form_submit_button("Register")
                
                if submit:
                    if username and password and confirm_password:
                        if password != confirm_password:
                            st.error("Passwords do not match.")
                        elif st.session_state.session_manager.create_user(username):
                            st.success("Registration successful! Please login.")
                        else:
                            st.error("Username already exists. Please choose another.")
                    else:
                        st.warning("Please fill in all fields.")

# Main application
def main_app():
    """Main application interface."""
    # Header with user info
    col1, col2, col3 = st.columns([1, 2, 1])
    with col1:
        st.markdown(f"### 👋 Welcome, {st.session_state.current_user}!")
    with col2:
        st.markdown("<h1 class='main-header'>🧠 Multi Agent AI Emotional Therapist</h1>", unsafe_allow_html=True)
    with col3:
        if st.button("🚪 Logout", width='stretch'):  # Fixed: use_container_width replaced
            st.session_state.session_manager.logout_user()
            st.session_state.logged_in = False
            st.session_state.current_user = None
            st.rerun()
    
    # Navigation tabs
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "💬 Chat", "📊 Dashboard", "🎮 Games", 
        "🧘 Breathing", "🎤 Voice", "📄 History"
    ])
    
    # Tab 1: Chat
    with tab1:
        chat_tab()
    
    # Tab 2: Dashboard
    with tab2:
        dashboard_tab()
    
    # Tab 3: Games
    with tab3:
        games_tab()
    
    # Tab 4: Breathing
    with tab4:
        breathing_tab()
    
    # Tab 5: Voice
    with tab5:
        voice_tab()
    
    # Tab 6: History & Export
    with tab6:
        history_tab()

def chat_tab():
    """Chat interface with all features."""
    # Get agents
    coordinator, emotion, cbt, mindfulness, planner = initialize_agents()
    
    # Voice handler
    voice_handler = create_voice_interface()
    
    st.markdown("<div id='chat_top' class='scroll-anchor'></div>", unsafe_allow_html=True)
    st.markdown(
        "<div class='scroll-nav'><a href='#chat_top'>⬆️ Back to Top</a>"
        "<a href='#chat_bottom'>⬇️ Jump to Bottom</a></div>",
        unsafe_allow_html=True
    )
    
    # Chat container
    chat_container = st.container()
    
    with chat_container:
        # Display chat history
        for message in st.session_state.chat_messages:
            if message.get('role') == 'user':
                with st.chat_message("user", avatar="👤"):
                    st.markdown(f"<div class='chat-message user-message'>{message['content']}</div>", 
                               unsafe_allow_html=True)
            else:
                with st.chat_message("assistant", avatar="🧠"):
                    st.markdown(f"<div class='chat-message assistant-message'>{message['content']}</div>", 
                               unsafe_allow_html=True)
                    
                    # Show details in expander
                    if 'details' in message:
                        with st.expander("📊 Analysis Details"):
                            if 'emotion_analysis' in message['details']:
                                emotion_data = message['details']['emotion_analysis']
                                st.json(emotion_data)
                            
                            if 'cbt_suggestions' in message['details']:
                                st.markdown("**CBT Suggestions:**")
                                st.write(message['details']['cbt_suggestions'])
                            
                            if 'mindfulness_practice' in message['details']:
                                st.markdown("**Mindfulness Practice:**")
                                st.write(message['details']['mindfulness_practice'])
    
    # Chat input
    col_input, col_voice = st.columns([4, 1])
    
    with col_input:
        user_input = st.chat_input("How are you feeling today?")
    
    with col_voice:
        if st.button("🎤", help="Voice input"):
            text = voice_handler.listen_for_speech()
            if text:
                user_input = text
                st.info(f"📝 You said: {text}")
    
    st.markdown("<div id='chat_bottom' class='scroll-anchor'></div>", unsafe_allow_html=True)

    # Process input
    if user_input:
        # Add user message
        st.session_state.chat_messages.append({
            "role": "user",
            "content": user_input
        })
        st.session_state.session_manager.add_chat_message("user", user_input)
        
        # Process with agents
        with st.spinner("🧠 Processing your message..."):
            try:
                # 1. Emotion detection
                emotion_data = emotion.detect_emotions(user_input)
                
                # 2. CBT intervention
                cbt_response = cbt.suggest_cbt_intervention(user_input, emotion_data)
                
                # 3. Mindfulness recommendation
                primary_emotion = emotion_data.get('emotions_detected', [''])[0] if emotion_data.get('emotions_detected') else None
                mindfulness_response = mindfulness.recommend_practice(user_input, primary_emotion)
                
                # 4. Wellness plan
                wellness_plan = planner.create_wellness_plan(user_input, emotion_data)
                
                # 5. Coordinate response
                combined_response = coordinator.process_user_message(
                    user_input,
                    context={
                        "emotion": emotion_data,
                        "cbt": cbt_response,
                        "mindfulness": mindfulness_response,
                        "plan": wellness_plan
                    }
                )
                
                # Create assistant message
                assistant_message = {
                    "role": "assistant",
                    "content": combined_response,
                    "details": {
                        "emotion_analysis": emotion_data,
                        "cbt_suggestions": cbt_response,
                        "mindfulness_practice": mindfulness_response,
                        "wellness_plan": wellness_plan
                    }
                }
                
                # Save to session
                st.session_state.chat_messages.append(assistant_message)
                st.session_state.session_manager.add_chat_message(
                    "assistant", 
                    combined_response,
                    assistant_message["details"]
                )
                
                # Voice response if enabled
                if st.session_state.voice_enabled:
                    voice_handler.speak_text(combined_response[:200])  # Speak first 200 chars
                
                # Update emotion history
                if emotion_data.get('emotions_detected'):
                    emotion_name = emotion_data['emotions_detected'][0]
                    intensity = emotion_data.get('intensity', 5)
                    st.session_state.emotion_history.append({
                        'timestamp': datetime.now(),
                        'emotion': emotion_name,
                        'intensity': intensity
                    })
                
                # Rerun to update display
                st.rerun()
                
            except Exception as e:
                st.error(f"Error processing message: {e}")
                logging.error(f"Processing error: {e}")

def dashboard_tab():
    """Dashboard with visualizations and statistics."""
    st.markdown("## 📊 Wellness Dashboard")
    
    # Get user stats
    stats = st.session_state.session_manager.get_user_stats()
    
    # Metrics row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Sessions", stats.get('total_sessions', 0))
    with col2:
        st.metric("Total Messages", stats.get('total_messages', 0))
    with col3:
        st.metric("Emotions Tracked", len(stats.get('emotions_detected', {})))
    with col4:
        st.metric("Exercises Completed", stats.get('exercises_completed', 0))
    
    # Emotion timeline graph
    st.markdown("### 📈 Emotion Timeline")
    
    emotion_df = st.session_state.session_manager.get_emotion_history()
    
    if not emotion_df.empty:
        # Line chart for emotion intensity over time
        fig = px.line(
            emotion_df,
            x='timestamp',
            y='intensity',
            color='emotion',
            title='Emotional Journey',
            labels={'intensity': 'Intensity (1-10)', 'timestamp': 'Time'},
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        
        # Add markers
        fig.update_traces(mode='lines+markers', marker=dict(size=8))
        fig.update_layout(
            hovermode='x unified',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            height=400
        )
        
        st.plotly_chart(fig, width='stretch')  # Fixed: use_container_width replaced
        
        # Emotion distribution chart
        st.markdown("### 🎯 Emotion Distribution")
        col1, col2 = st.columns(2)
        
        with col1:
            # Pie chart
            emotion_counts = emotion_df['emotion'].value_counts()
            fig_pie = px.pie(
                values=emotion_counts.values,
                names=emotion_counts.index,
                title='Emotion Distribution',
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            fig_pie.update_layout(height=350)
            st.plotly_chart(fig_pie, width='stretch')  # Fixed: use_container_width replaced
        
        with col2:
            # Bar chart for intensity by emotion
            avg_intensity = emotion_df.groupby('emotion')['intensity'].mean().sort_values(ascending=True)
            fig_bar = px.bar(
                x=avg_intensity.values,
                y=avg_intensity.index,
                orientation='h',
                title='Average Intensity by Emotion',
                labels={'x': 'Average Intensity', 'y': 'Emotion'},
                color=avg_intensity.values,
                color_continuous_scale='RdBu'
            )
            fig_bar.update_layout(height=350, showlegend=False)
            st.plotly_chart(fig_bar, width='stretch')  # Fixed: use_container_width replaced
        
        # Recent emotions
        st.markdown("### 🔄 Recent Emotions")
        recent_emotions = emotion_df.tail(10)
        if not recent_emotions.empty:
            for _, row in recent_emotions.iterrows():
                emoji = {
                    'joy': '😊', 'sadness': '😢', 'anger': '😡', 
                    'fear': '😨', 'calm': '😌', 'anxiety': '😰',
                    'hope': '🌟', 'gratitude': '🙏', 'pride': '🦁'
                }.get(row['emotion'].lower(), '😐')
                
                st.markdown(
                    f"{emoji} **{row['emotion'].title()}** - "
                    f"Intensity: {row['intensity']}/10 "
                    f"({row['timestamp'].strftime('%I:%M %p')})"
                )
    else:
        st.info("Start chatting to see your emotional journey visualized here!")

def games_tab():
    """Interactive games section."""
    st.markdown("## 🎮 Interactive Wellness Games")
    st.markdown("Learn about emotions through fun, interactive games!")
    
    # Initialize games
    if 'emotion_game' not in st.session_state:
        st.session_state.emotion_game = EmotionMatchingGame()
    
    if 'music_game' not in st.session_state:
        st.session_state.music_game = CalmMusicGame()
    
    # Game selection
    game_choice = st.selectbox(
        "Choose a game",
        ["Emotion Matching", "Calm Music Notes", "Emotion Explorer"]
    )
    
    if game_choice == "Emotion Matching":
        emotion_matching_game()
    elif game_choice == "Calm Music Notes":
        calm_music_game()
    else:
        emotion_explorer_game()

def emotion_matching_game():
    """Emotion matching game implementation."""
    st.markdown("### 🎯 Match the Emotion to its Description")
    
    game = st.session_state.emotion_game
    
    # Game controls
    col1, col2 = st.columns(2)
    with col1:
        num_pairs = st.slider("Number of pairs", 2, 6, 4)
    with col2:
        if st.button("🔄 New Game", width='stretch'):  # Fixed
            st.session_state.game_pairs = game.get_random_pairs(num_pairs)
            st.session_state.game_answers = {}
            st.session_state.game_submitted = False
            st.rerun()
    
    # Initialize game
    if 'game_pairs' not in st.session_state:
        st.session_state.game_pairs = game.get_random_pairs(num_pairs)
        st.session_state.game_answers = {}
        st.session_state.game_submitted = False
    
    # Display game
    if not st.session_state.game_submitted:
        st.markdown("#### Match each emotion to its correct description:")
        
        # Create shuffled lists
        emotions = [pair["emotion"] for pair in st.session_state.game_pairs]
        descriptions = [pair["description"] for pair in st.session_state.game_pairs]
        
        # Shuffle descriptions for matching
        import random
        shuffled_descriptions = descriptions.copy()
        random.shuffle(shuffled_descriptions)
        
        # Display matching interface
        for i, emotion in enumerate(emotions):
            cols = st.columns([1, 2])
            with cols[0]:
                st.markdown(f"**{emotion}**")
                st.caption(f"Emotion {i+1}")
            
            with cols[1]:
                # Select description for this emotion
                selected = st.selectbox(
                    f"Select description for {emotion}",
                    [""] + shuffled_descriptions,
                    key=f"match_{emotion}",
                    label_visibility="collapsed"
                )
                if selected:
                    st.session_state.game_answers[emotion] = selected
        
        # Submit button
        if st.button("Check Answers", width='stretch'):  # Fixed
            st.session_state.game_submitted = True
            st.rerun()
    
    else:
        # Show results
        st.markdown("### 📊 Results")
        
        correct_count = 0
        for pair in st.session_state.game_pairs:
            emotion = pair["emotion"]
            user_answer = st.session_state.game_answers.get(emotion, "")
            is_correct = user_answer == pair["description"]
            
            if is_correct:
                correct_count += 1
            
            col1, col2, col3 = st.columns([2, 3, 1])
            with col1:
                st.markdown(f"**{emotion}**")
            with col2:
                st.markdown(f"{user_answer}")
            with col3:
                st.markdown(f"{'✅' if is_correct else '❌'}")
        
        # Score
        score = correct_count / len(st.session_state.game_pairs) * 100
        st.progress(score / 100)
        st.markdown(f"### Your Score: {correct_count}/{len(st.session_state.game_pairs)} ({score:.0f}%)")
        
        if score == 100:
            st.balloons()
            st.success("🌟 Perfect! You're an emotion expert!")
        elif score >= 70:
            st.success("👍 Great job! Keep learning about emotions!")
        else:
            st.info("📚 Review the correct matches and try again!")
        
        if st.button("🔄 Play Again", width='stretch'):  # Fixed
            st.session_state.game_pairs = game.get_random_pairs(num_pairs)
            st.session_state.game_answers = {}
            st.session_state.game_submitted = False
            st.rerun()

def calm_music_game():
    """Calm music notes game."""
    st.markdown("### 🎵 Create Calming Melodies")
    
    game = st.session_state.music_game
    
    # Display notes
    st.markdown("#### Click the notes to create a calming melody!")
    
    # Note buttons
    cols = st.columns(8)
    melody = []
    
    for i, note in enumerate(game.notes):
        with cols[i]:
            if st.button(
                f"{note}",
                key=f"note_{note}",
                width='stretch',  # Fixed
                help=f"Emotion: {game.note_emotions[note]}"
            ):
                note_data = game.play_note(note)
                melody.append(note_data)
                st.session_state.current_melody = melody
                st.success(f"🎵 {note} - {note_data['emotion']}")
                
                # Animate the note
                st.markdown(f"""
                    <div class='music-note' style='color: {note_data["color"]};'>
                        ♪
                    </div>
                """, unsafe_allow_html=True)
    
    # Display current melody
    if 'current_melody' in st.session_state and st.session_state.current_melody:
        st.markdown("#### Your Melody:")
        
        # Show notes in sequence
        melody_notes = [m["note"] for m in st.session_state.current_melody]
        st.markdown(" ".join([f"🎵 {n}" for n in melody_notes]))
        
        # Emotion pattern
        emotion_pattern = game.get_emotion_pattern(st.session_state.current_melody)
        st.markdown(f"**Emotion Pattern:** {emotion_pattern['pattern']}")
        
        # Generate calming suggestion
        if len(st.session_state.current_melody) >= 3:
            st.markdown("#### 🌟 Suggested Calming Melody:")
            calm_melody = game.generate_calm_melody("Calm")
            calm_notes = [m["note"] for m in calm_melody]
            st.markdown(" ".join([f"🎵 {n}" for n in calm_notes]))
            
            # Play calm melody
            if st.button("▶️ Play Calm Melody", width='stretch'):  # Fixed
                for note in calm_notes:
                    with st.empty():
                        st.markdown(f"### 🎵 {note}")
                        time.sleep(0.3)
                st.success("✨ That was calming!")
        
        # Clear melody
        if st.button("🗑️ Clear Melody", width='stretch'):  # Fixed
            st.session_state.current_melody = []
            st.rerun()
    
    # Game info
    with st.expander("ℹ️ How to Play"):
        st.markdown("""
        1. Click on different notes to create a melody
        2. Each note has an associated emotion
        3. Try to create a calming pattern
        4. See suggested calming melodies for inspiration
        5. Use this to practice emotional regulation through music
        """)

def emotion_explorer_game():
    """Emotion explorer game."""
    st.markdown("### 🔍 Explore Emotions")
    
    # Emotion cards
    emotions = [
        {"name": "Joy", "emoji": "😊", "color": "#FFD93D", "description": "A feeling of great pleasure and happiness"},
        {"name": "Calm", "emoji": "😌", "color": "#6BCB77", "description": "A feeling of peace, tranquility, and relaxation"},
        {"name": "Sadness", "emoji": "😢", "color": "#4D96FF", "description": "A feeling of sorrow or unhappiness"},
        {"name": "Anger", "emoji": "😡", "color": "#FF6B6B", "description": "A strong feeling of annoyance or hostility"},
        {"name": "Fear", "emoji": "😨", "color": "#9B59B6", "description": "An unpleasant emotion caused by threat or danger"},
        {"name": "Hope", "emoji": "🌟", "color": "#FFA94D", "description": "A feeling of expectation and desire for a particular thing"},
    ]
    
    # Display as cards
    for i in range(0, len(emotions), 3):
        cols = st.columns(3)
        for j in range(3):
            if i + j < len(emotions):
                emotion = emotions[i + j]
                with cols[j]:
                    with st.container():
                        st.markdown(f"""
                            <div class='game-card'>
                                <div style='text-align: center;'>
                                    <div style='font-size: 3rem;'>{emotion['emoji']}</div>
                                    <div class='game-title'>{emotion['name']}</div>
                                    <div style='color: #666; font-size: 0.9rem;'>
                                        {emotion['description']}
                                    </div>
                                </div>
                            </div>
                        """, unsafe_allow_html=True)
                        
                        # Quick actions
                        if st.button(f"🧘 Calm {emotion['name']}", key=f"calm_{emotion['name']}", width='stretch'):  # Fixed
                            st.info(f"Take a moment to breathe and acknowledge {emotion['name'].lower()}...")
                            time.sleep(1)
                            st.success("You're practicing emotional awareness!")
                        
                        if st.button(f"💭 Reflect {emotion['name']}", key=f"reflect_{emotion['name']}", width='stretch'):  # Fixed
                            st.info(f"How does {emotion['name'].lower()} feel in your body right now?")
                            reflection = st.text_area(f"Share your reflection on {emotion['name'].lower()}:", key=f"reflect_text_{emotion['name']}")
                            if reflection:
                                st.success("Thank you for sharing! This awareness is powerful.")

def breathing_tab():
    """Breathing exercise with animation."""
    st.markdown("## 🧘 Guided Breathing Exercise")
    st.markdown("Follow the circle animation to practice mindful breathing")
    
    # Initialize breathing exercise
    breathing = create_breathing_exercise()
    
    # Exercise settings
    col1, col2 = st.columns(2)
    with col1:
        breathing_cycles = st.slider("Number of breathing cycles", 3, 10, 5)
    with col2:
        if st.button("🔄 Start Breathing Exercise", width='stretch'):  # Fixed
            breathing.start_exercise()
    
    # Display breathing animation
    if breathing.is_running:
        st.markdown("### 🌬️ Follow the breathing animation")
        
        # Animation container
        animation_container = st.empty()
        
        # Run breathing exercise
        try:
            for _ in range(breathing_cycles):
                for _ in range(4):  # 4 phases
                    elapsed = breathing.update()
                    animation_container.plotly_chart(
                        breathing._create_circle_animation(
                            breathing.get_animation_data(elapsed)
                        ),
                        width='stretch'  # Fixed
                    )
                    time.sleep(0.5)
                breathing.breath_count += 1
            
            # Completion
            st.balloons()
            st.success(f"🌟 Great job! You completed {breathing_cycles} breathing cycles!")
            st.info("Notice how you feel. Take a moment to appreciate your practice.")
            
            # Reset
            breathing.stop_exercise()
            
        except Exception as e:
            st.warning("Exercise interrupted. Please try again.")
            breathing.stop_exercise()
    
    else:
        # Preview of breathing exercise
        st.markdown("### Preview")
        st.markdown("Click 'Start Breathing Exercise' to begin")
        
        # Static preview
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.markdown("""
                <div style='text-align: center;'>
                    <div style='
                        width: 200px;
                        height: 200px;
                        border-radius: 50%;
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        margin: 0 auto;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        color: white;
                        font-size: 20px;
                    '>
                        Ready to Breathe
                    </div>
                </div>
            """, unsafe_allow_html=True)
        
        st.info("💡 The circle will expand when you breathe in and contract when you breathe out")
        
        with st.expander("ℹ️ Breathing Technique"):
            st.markdown("""
            **4-4-4-2 Breathing Pattern:**
            1. 🟢 Inhale for 4 seconds
            2. 🟡 Hold for 4 seconds
            3. 🔵 Exhale for 4 seconds
            4. ⚪ Rest for 2 seconds
            
            **Benefits:**
            - Reduces stress and anxiety
            - Lowers blood pressure
            - Improves focus and concentration
            - Promotes relaxation and calm
            """)

def voice_tab():
    """Voice settings and controls."""
    st.markdown("## 🎤 Voice Settings")
    
    voice_handler = create_voice_interface()
    
    # Toggle voice
    col1, col2 = st.columns(2)
    with col1:
        st.session_state.voice_enabled = st.toggle("Enable Voice Responses", st.session_state.voice_enabled)
    
    with col2:
        if st.button("🎤 Test Microphone", width='stretch'):  # Fixed
            text = voice_handler.listen_for_speech()
            if text:
                st.success(f"✅ Heard: {text}")
                voice_handler.speak_text("I heard you clearly!")
    
    # Voice settings
    st.markdown("### ⚙️ Voice Settings")
    
    if voice_handler.tts_engine:
        # Voice selection
        voices = voice_handler.tts_engine.getProperty('voices')
        voice_options = [f"{v.name} ({v.id})" for v in voices]
        selected_voice = st.selectbox("Select Voice", voice_options, index=0)
        
        # Rate control
        rate = st.slider("Speech Rate", 100, 200, 150)
        voice_handler.tts_engine.setProperty('rate', rate)
        
        # Volume control
        volume = st.slider("Volume", 0.0, 1.0, 0.9)
        voice_handler.tts_engine.setProperty('volume', volume)
    
    # Voice tips
    with st.expander("💡 Voice Tips"):
        st.markdown("""
        **For best voice recognition:**
        - Speak clearly and at a moderate pace
        - Reduce background noise
        - Position microphone close to your mouth
        - Speak in complete sentences
        
        **Voice commands you can try:**
        - "I'm feeling anxious"
        - "Help me relax"
        - "I need to calm down"
        - "Practice breathing with me"
        """)

def history_tab():
    """Chat history and export."""
    st.markdown("<div id='history_top' class='scroll-anchor'></div>", unsafe_allow_html=True)
    st.markdown("## 📄 Chat History & Export")
    st.markdown(
        "<div class='scroll-nav'><a href='#history_top'>⬆️ Back to Top</a>"
        "<a href='#history_bottom'>⬇️ Jump to Bottom</a></div>",
        unsafe_allow_html=True
    )
    
    # Get chat history
    chat_history = st.session_state.session_manager.get_chat_history()
    
    if chat_history:
        # Summary stats
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Messages", len(chat_history))
        with col2:
            user_msgs = [m for m in chat_history if m.get('role') == 'user']
            st.metric("User Messages", len(user_msgs))
        with col3:
            assistant_msgs = [m for m in chat_history if m.get('role') == 'assistant']
            st.metric("Assistant Messages", len(assistant_msgs))
        
        # Export options
        st.markdown("### 📥 Export Options")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📄 Export Chat to PDF", width='stretch'):  # Fixed
                with st.spinner("Generating PDF..."):
                    try:
                        exporter = PDFExporter()
                        pdf_bytes = exporter.export_chat_history(
                            chat_history,
                            st.session_state.current_user
                        )
                        st.download_button(
                            label="⬇️ Download PDF",
                            data=pdf_bytes,
                            file_name=f"therapy_chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                            mime="application/pdf",
                            width='stretch'  # Fixed
                        )
                    except Exception as e:
                        st.error(f"Error generating PDF: {e}")
        
        with col2:
            if st.button("📊 Export Emotion Report", width='stretch'):  # Fixed
                with st.spinner("Generating emotion report..."):
                    try:
                        emotion_df = st.session_state.session_manager.get_emotion_history()
                        if not emotion_df.empty:
                            exporter = PDFExporter()
                            pdf_bytes = exporter.export_emotion_report(
                                emotion_df,
                                st.session_state.current_user
                            )
                            st.download_button(
                                label="⬇️ Download Report",
                                data=pdf_bytes,
                                file_name=f"emotion_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                                mime="application/pdf",
                                width='stretch'  # Fixed
                            )
                        else:
                            st.warning("No emotion data available for report.")
                    except Exception as e:
                        st.error(f"Error generating report: {e}")
        
        # Display history with safe timestamp handling
        st.markdown("### 📜 Full Conversation History")
        with st.expander("View All Messages"):
            for msg in chat_history:
                # Safe timestamp handling
                timestamp = "Unknown time"
                if 'timestamp' in msg:
                    try:
                        dt = datetime.fromisoformat(msg['timestamp'])
                        timestamp = dt.strftime('%Y-%m-%d %I:%M %p')
                    except:
                        timestamp = "Invalid time"
                elif 'created_at' in msg:
                    try:
                        dt = datetime.fromisoformat(msg['created_at'])
                        timestamp = dt.strftime('%Y-%m-%d %I:%M %p')
                    except:
                        timestamp = "Invalid time"
                
                role_emoji = "👤" if msg.get('role') == 'user' else "🧠"
                role_name = msg.get('role', 'unknown').title()
                content = msg.get('content', 'No content')
                
                st.markdown(f"""
                    <div style='
                        background: {"#E3F2FD" if msg.get('role') == 'user' else "#E8F5E9"};
                        padding: 0.8rem;
                        border-radius: 8px;
                        margin: 0.5rem 0;
                        border-left: 4px solid {"#1976D2" if msg.get('role') == 'user' else "#4CAF50"};
                    '>
                        <div style='display: flex; justify-content: space-between;'>
                            <span><strong>{role_emoji} {role_name}</strong></span>
                            <span style='color: #888; font-size: 0.8rem;'>{timestamp}</span>
                        </div>
                        <div style='margin-top: 0.3rem;'>{content}</div>
                    </div>
                """, unsafe_allow_html=True)
            st.markdown("<div id='history_bottom' class='scroll-anchor'></div>", unsafe_allow_html=True)
    else:
        st.info("No chat history yet. Start a conversation!")

# Main
def main():
    """Main application entry point."""
    if not st.session_state.logged_in:
        login_page()
    else:
        main_app()

if __name__ == "__main__":
    main()