# AI Mentor Hub

## Overview
The **AI Mentor Hub** is an interactive chatbot application built with Streamlit that provides mentorship and guidance through AI. It offers multiple specialized mentor modes and integrates advanced AI models for a seamless user experience.

## Key Features
- Multiple mentor modes: **Hackathon Mentor, Startup Pitch Coach, Career Advisor**
- Integration with **OpenAI** and **Google Gemini** AI models
- Modern UI with animations, responsive design, and professional typography
- Session management for saving conversation history
- Interactive chat interface with loading animations and micro-interactions

## Technical Stack
- **Frontend:** Streamlit with custom HTML/CSS/JavaScript enhancements
- **Backend:** Python with Streamlit server
- **AI Integration:** OpenAI API and Google Gemini API
- **UI Components:** Custom animations, parallax backgrounds, responsive layouts

## Setup and Installation
### Prerequisites
- Python 3.7+ installed
- API keys for OpenAI and/or Google Gemini (optional; default keys are pre-configured)

### Steps
# Step 1: Clone the Repository
```bash
git clone https://github.com/TROJANmocX/AI-hackathon-mentor-bot.git
cd AI-hackathon-mentor-bot
```
# Step 2: Create and Activate Virtual Environment
```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

# Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

# Step 4: Configure Environment Variables (Optional)
```bash
# Create a .env file in the project root with your API keys:
# OPENAI_API_KEY=your_openai_api_key_here
# GEMINI_API_KEY=your_gemini_api_key_here
```
# Step 5: Run the Application
```bash
streamlit run app.py
```


## Extending the Bot
- Add new mentor skills in mentor_brain.py
- Add new endpoints in api/server.py
- Connect to hackathon APIs for schedules, leaderboards, or judging
- Build a frontend (React/Next.js) for interactive UI

## Privacy & Security
- All user queries stay local unless API integrations are added
- No sensitive hackathon data is stored permanently
- Configurable privacy settings

## Future Roadmap
- Multi-language mentor support
- Live coding help integration
- Real-time hackathon leaderboard insights
- Personalized mentor personalities
-Collaboration with team voice/chat features
