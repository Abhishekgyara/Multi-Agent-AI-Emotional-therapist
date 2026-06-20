# 🧠 Multi-Agent Emotional Therapist

An AI-powered emotional wellness companion built with Google's Agent Development Kit (ADK), Gemini AI, and Streamlit. This application provides empathetic support through specialized AI agents that work together to understand and respond to your emotional needs.


(Checkout the execution screenshots in Issues section)
---

## ✨ Features

### 🤖 Multi-Agent Architecture
- **Coordinator Agent**: Orchestrates the conversation and synthesizes responses
- **Emotion Agent**: Detects and analyzes emotions using pattern recognition
- **CBT Agent**: Provides Cognitive Behavioral Therapy techniques
- **Mindfulness Agent**: Recommends personalized relaxation exercises
- **Planner Agent**: Creates daily wellness plans based on emotional state

### 🎮 Interactive Features
- **Emotion Matching Game**: Match emotions to their descriptions with visual feedback
- **Calm Music Notes**: Create calming melodies with interactive musical notes
- **Emotion Explorer**: Learn about different emotions through interactive cards
- **Guided Breathing Exercise**: Animated breathing exercises with visual feedback

### 📊 Visual Analytics
- **Emotion Timeline**: Track your emotional journey with interactive graphs
- **Emotion Distribution**: Visualize emotional patterns with pie charts
- **Intensity Tracking**: Monitor emotional intensity levels
- **Progress Dashboard**: View wellness statistics at a glance

### 🗣️ Voice Integration
- **Speech-to-Text**: Speak your thoughts naturally
- **Text-to-Speech**: Hear responses in a calming voice
- **Voice Settings**: Customize rate, volume, and voice selection

### 📝 Session Management
- **User Authentication**: Secure login and registration
- **Chat History**: Persistent conversation storage
- **Data Export**: Export conversations and reports to PDF
- **User Dashboard**: Personalized wellness insights

### 🧘 Wellness Tools
- **Guided Breathing Exercise**: Animated breathing with visual feedback
- **Mindfulness Practices**: Curated relaxation techniques
- **Wellness Planning**: Personalized daily routines and actionable steps
- **Quick Actions**: One-click breathing exercises and reflections

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10 or higher
- Google Gemini API Key ([Get it here](https://aistudio.google.com/))

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd Emotional_Therapist_Application

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
echo "GOOGLE_API_KEY=your_api_key_here" > .env
echo "GOOGLE_MODEL=gemini-2.0-flash-exp" >> .env

# Run the application
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## 📁 Project Structure

```
Emotional_Therapist_Application/
├── app.py                          # Main application
├── requirements.txt                # Dependencies
├── .env                           # Environment variables
│
├── agents/                        # AI Agents
│   ├── coordinator.py            # Conversation orchestrator
│   ├── emotion.py                # Emotion detection
│   ├── cbt.py                    # CBT techniques
│   ├── mindfulness.py            # Mindfulness practices
│   └── planner.py                # Wellness planning
│
├── components/                    # UI Components
│   ├── voice_handler.py          # Voice integration
│   ├── export_handler.py         # PDF export
│   ├── game_logic.py             # Game mechanics
│   └── breathing_animation.py    # Breathing exercise
│
├── utils/                         # Utilities
│   ├── prompts.py                # Agent prompts
│   └── session_manager.py        # Session management
│
└── data/
    └── sessions/                  # User session data
```

---

## 🎯 Usage Guide

### Getting Started
1. **Register**: Create a new account with username and password
2. **Login**: Access your personalized dashboard
3. **Start Chatting**: Begin your emotional wellness journey

### Chat Interface
- Type your thoughts or feelings in the chat input
- Use the microphone button 🎤 for voice input
- View detailed analysis in expandable sections
- Track your emotional journey on the dashboard

### Wellness Dashboard
- View emotional timeline graphs with intensity tracking
- Track emotional distribution patterns
- Monitor intensity levels over time
- View session statistics and progress metrics

### Interactive Games
1. **Emotion Matching**: Match emotions to descriptions with scoring
2. **Calm Music Notes**: Create calming melodies with musical notes
3. **Emotion Explorer**: Learn about emotions through interactive cards

### Breathing Exercise
1. Select number of breathing cycles (3-10)
2. Click "Start Breathing Exercise"
3. Follow the animated circle guide
4. Track your progress and breath count

### Voice Features
- Enable/disable voice responses
- Test microphone functionality
- Customize voice settings (rate, volume, voice selection)

### Export & History
- Export chat history to PDF with professional formatting
- Generate emotion reports with visual summaries
- View full conversation history with timestamps
- Clear history when needed

---

## 🧠 How It Works

### Multi-Agent System

The application uses a collaborative multi-agent system:

1. **User Input**: User sends a message through text or voice
2. **Emotion Analysis**: Emotion Agent detects and analyzes emotions with intensity scoring
3. **CBT Intervention**: CBT Agent suggests healthier thinking patterns
4. **Mindfulness Practice**: Mindfulness Agent recommends relaxation exercises
5. **Wellness Plan**: Planner Agent creates a personalized daily plan
6. **Response Synthesis**: Coordinator Agent combines all responses into one empathetic reply

### Agent Collaboration Flow

```
User Message → Coordinator Agent
    ↓
Emotion Agent → Detects emotions
CBT Agent → Suggests cognitive restructuring
Mindfulness Agent → Recommends practices
Planner Agent → Creates wellness plan
    ↓
Coordinator Agent → Synthesizes response
    ↓
User ← Empathetic Reply
```

---

## 🔧 Advanced Configuration

### Model Selection
Change the Gemini model in `.env`:
```env
# For higher quota (60 req/min)
GOOGLE_MODEL=gemini-1.5-flash

# For experimental features
GOOGLE_MODEL=gemini-2.0-flash-exp

# For most capable (10 req/min)
GOOGLE_MODEL=gemini-1.5-pro
```

### Custom Prompts
Edit `utils/prompts.py` to customize agent personalities and responses.

### Voice Settings
Modify voice parameters in the Voice tab:
- **Speech Rate**: 100-200 words per minute
- **Volume**: 0.0 to 1.0
- **Voice Selection**: Choose from available system voices

---

## 🛠️ Troubleshooting

### Common Issues

**ModuleNotFoundError: No module named 'dotenv'**
```bash
pip install python-dotenv
```

**Quota Exceeded Error**
- Switch to a model with higher quota (e.g., `gemini-1.5-flash`)
- Wait for quota reset at midnight PT
- Implement retry logic with exponential backoff



**Import Errors**
```bash
python fix_agents_final.py  # Run the fix script
```

### Logs
```bash
streamlit run app.py --logger.level=debug
```

---

## 📊 Performance Tips

1. Use `gemini-1.5-flash` for faster responses (60 req/min)
2. Clear cache periodically: `streamlit cache clear`
3. Disable unused features in settings
4. Use Wi-Fi for better voice recognition
5. Use `width='stretch'` instead of deprecated `use_container_width`

---


## ⚠️ Disclaimer

This is an AI-powered tool for emotional support and wellness. It is **not a substitute** for professional therapy, counseling, or medical advice. Always seek the advice of qualified mental health professionals for serious concerns.

### Emergency Resources
- **Crisis Text Line**: Text HOME to 741741
- **National Suicide Prevention Lifeline**: 988
- **Emergency**: 911

---

## Technologies (Important)

- **Google ADK**: Agent Development Kit framework
- **Gemini AI**: Language model for intelligent responses
- **Streamlit**: Web application framework
- **Plotly**: Data visualizations
- **Pyttsx3**: Text-to-speech engine
- **SpeechRecognition**: Speech-to-text capabilities

---


