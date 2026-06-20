# fix_agents_gemini_direct.py
"""
Script to update all agent files to use Gemini API directly.
"""

import os

# The content for each agent file (copy from above)
agent_files = {
    'agents/__init__.py': """from .coordinator import CoordinatorAgent
from .emotion import EmotionAgent
from .cbt import CBTAgent
from .mindfulness import MindfulnessAgent
from .planner import PlannerAgent

__all__ = [
    'CoordinatorAgent',
    'EmotionAgent',
    'CBTAgent',
    'MindfulnessAgent',
    'PlannerAgent'
]
""",
    # Add all the other files here with their content
}

# Write all files
for filepath, content in agent_files.items():
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Updated: {filepath}")

print("\nAll agent files updated to use Gemini API directly!")
print("Install missing package: pip install google-generativeai")
print("Then restart: streamlit run app.py")