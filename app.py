import streamlit as st
from streamlit_chat import message
import openai
import re
import os
import json
import uuid
import logging
from datetime import datetime
import requests
from fpdf import FPDF
import markdown
import base64
from streamlit_option_menu import option_menu
from streamlit_extras.colored_header import colored_header
from streamlit_extras.add_vertical_space import add_vertical_space
from streamlit_extras.stylable_container import stylable_container
from streamlit_lottie import st_lottie
from dotenv import load_dotenv

# Configure logging
logger = logging.getLogger("ai_mentor_hub")
logger.setLevel(logging.INFO)

# Create file handler for app.log (general application logs)
file_handler = logging.FileHandler("app.log")
file_handler.setLevel(logging.INFO)

# Create console handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)

# Create formatter and add it to the handlers
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
file_handler.setFormatter(formatter)
console_handler.setFormatter(formatter)

# Add the handlers to the logger
logger.addHandler(file_handler)
logger.addHandler(console_handler)

# Create a separate logger for API calls
api_logger = logging.getLogger("ai_mentor_hub.api")
api_logger.setLevel(logging.INFO)

# Create file handler for api.log (API-specific logs)
api_file_handler = logging.FileHandler("api.log")
api_file_handler.setLevel(logging.INFO)
api_file_handler.setFormatter(formatter)

# Add the handler to the API logger
api_logger.addHandler(api_file_handler)
api_logger.propagate = False  # Prevent duplicate logs in app.log

logger.info("Starting AI Mentor Hub application")
api_logger.info("API logging initialized")

# Load environment variables
load_dotenv()
logger.info("Environment variables loaded")

# ========== CONSTANTS ==========
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "OPENAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "GEMINI_API_KEY")
SESSION_DIR = "sessions"
USE_GEMINI = os.getenv("USE_GEMINI", "True").lower() == "true"  # Read from .env and default to True

# Load environment variables
load_dotenv()
logger.info("Environment variables loaded")

# ========== CONSTANTS ==========
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
SESSION_DIR = "sessions"
USE_GEMINI = os.getenv("USE_GEMINI", "True").lower() == "true"  # Read from .env and default to True

# Log the loaded keys for debugging (ensure sensitive data is not logged)
if OPENAI_API_KEY:
    logger.info("OpenAI API key loaded successfully.")
else:
    logger.warning("OpenAI API key not found. Please check your .env file.")

if GEMINI_API_KEY:
    logger.info("Gemini API key loaded successfully.")
else:
    logger.warning("Gemini API key not found. Please check your .env file.")GEMINI_API_KEY")
SESSION_DIR = "sessions"
USE_GEMINI = True  # Set to True to use Gemini API instead of OpenAI

# ========== HELPER FUNCTIONS ==========
def sanitize_unicode(text: str) -> str:
    """Clean text of unicode characters"""
    if not text:
        return ""
    return re.sub(r'[^\x00-\x7F]+', ' ', text)

def reverse_text(text: str) -> str:
    """Reverse text for puzzle mode"""
    return text[::-1]

def load_lottie_url(url: str):
    """Load Lottie animation from URL"""
    try:
        r = requests.get(url)
        if r.status_code != 200:
            return None
        return r.json()
    except:
        return None

def get_gemini_response(prompt: str, mode: str, system_prompt: str = None) -> str:
    """Get response from Google Gemini API"""
    try:
        import google.generativeai as genai
        
        api_logger.info(f"Initializing Gemini API call with mode: {mode}")
        genai.configure(api_key=GEMINI_API_KEY)
        
        if not system_prompt:
            system_prompts = {
                "Hackathon Mentor": "You are an expert hackathon mentor helping developers build innovative projects. Provide concise, actionable advice.",
                "Startup Pitch Coach": "You are a startup pitch coach helping founders perfect their pitch. Focus on clarity, impact, and investor appeal.",
                "Career Advisor": "You are a tech career advisor helping professionals navigate their career path. Provide practical guidance for growth."
            }
            system_prompt = system_prompts.get(mode, system_prompts["Hackathon Mentor"])
            api_logger.info(f"Using system prompt for mode: {mode}")
        
        # Configure the generative model
        generation_config = {
            "temperature": 0.7,
            "top_p": 1,
            "top_k": 1,
            "max_output_tokens": 1000,
        }
        api_logger.info(f"Gemini API configuration: {generation_config}")
        
        # Create the model
        model = genai.GenerativeModel(
            model_name="gemini-pro",
            generation_config=generation_config
        )
        api_logger.info("Gemini model initialized: gemini-pro")
        
        # Create a chat session
        chat = model.start_chat(history=[])
        
        # Add system prompt as a virtual message
        full_prompt = f"{system_prompt}\n\nUser: {prompt}"
        api_logger.info(f"Sending prompt to Gemini API: {prompt[:50]}..." if len(prompt) > 50 else f"Sending prompt to Gemini API: {prompt}")
        
        # Get response
        start_time = datetime.datetime.now()
        response = chat.send_message(full_prompt)
        end_time = datetime.datetime.now()
        response_time = (end_time - start_time).total_seconds()
        
        api_logger.info(f"Gemini API call successful in {response_time:.2f} seconds")
        logger.info(f"Received Gemini API response in {response_time:.2f} seconds")
        
        return response.text
    except Exception as e:
        error_msg = f"Gemini API Error: {str(e)}"
        api_logger.error(error_msg)
        logger.error(error_msg)
        st.error(error_msg)
        return f"I encountered an error: {str(e)}"

def get_openai_response(prompt: str, mode: str, system_prompt: str = None) -> str:
    """Get response from OpenAI API"""
    try:
        api_logger.info(f"Initializing OpenAI API call with mode: {mode}")
        client = openai.OpenAI(api_key=OPENAI_API_KEY)
        
        if not system_prompt:
            system_prompts = {
                "Hackathon Mentor": "You are an expert hackathon mentor helping developers build innovative projects. Provide concise, actionable advice.",
                "Startup Pitch Coach": "You are a startup pitch coach helping founders perfect their pitch. Focus on clarity, impact, and investor appeal.",
                "Career Advisor": "You are a tech career advisor helping professionals navigate their career path. Provide practical guidance for growth."
            }
            system_prompt = system_prompts.get(mode, system_prompts["Hackathon Mentor"])
            api_logger.info(f"Using system prompt for mode: {mode}")
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
        api_logger.info(f"Sending prompt to OpenAI API: {prompt[:50]}..." if len(prompt) > 50 else f"Sending prompt to OpenAI API: {prompt}")
        
        # Record start time for response time tracking
        start_time = datetime.datetime.now()
        
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            temperature=0.7,
            max_tokens=1000
        )
        
        # Calculate response time
        end_time = datetime.datetime.now()
        response_time = (end_time - start_time).total_seconds()
        
        api_logger.info(f"OpenAI API call successful in {response_time:.2f} seconds")
        logger.info(f"Received OpenAI API response in {response_time:.2f} seconds")
        
        return response.choices[0].message.content
    except Exception as e:
        error_msg = f"OpenAI API Error: {str(e)}"
        api_logger.error(error_msg)
        logger.error(error_msg)
        st.error(error_msg)
        return f"I encountered an error: {str(e)}"

def get_chat_response(prompt: str, mode: str, system_prompt: str = None) -> str:
    """Get response from selected AI API"""
    api_name = 'Gemini' if USE_GEMINI else 'OpenAI'
    logger.info(f"Getting chat response using {api_name} API")
    api_logger.info(f"API request initiated - Using {api_name} API for mode: {mode}")
    
    if USE_GEMINI:
        return get_gemini_response(prompt, mode, system_prompt)
    else:
        return get_openai_response(prompt, mode, system_prompt)

def save_session(session_id: str, messages: list):
    """Save chat session to file"""
    if not os.path.exists(SESSION_DIR):
        os.makedirs(SESSION_DIR)
        logger.info(f"Created sessions directory: {SESSION_DIR}")
    
    session_file = os.path.join(SESSION_DIR, f"{session_id}.json")
    with open(session_file, 'w') as f:
        json.dump({
            "id": session_id,
            "timestamp": datetime.now().isoformat(),
            "messages": messages
        }, f)
    logger.info(f"Saved session {session_id} with {len(messages)} messages")

def load_session(session_id: str) -> list:
    """Load chat session from file"""
    session_file = os.path.join(SESSION_DIR, f"{session_id}.json")
    if os.path.exists(session_file):
        with open(session_file, 'r') as f:
            data = json.load(f)
            messages = data.get("messages", [])
            logger.info(f"Loaded session {session_id} with {len(messages)} messages")
            return messages
    logger.warning(f"Session file not found: {session_file}")
    return []

def list_sessions() -> list:
    """List all saved sessions"""
    if not os.path.exists(SESSION_DIR):
        logger.info(f"Sessions directory not found: {SESSION_DIR}")
        return []
    
    sessions = []
    for file in os.listdir(SESSION_DIR):
        if file.endswith(".json"):
            session_id = file.replace(".json", "")
            session_file = os.path.join(SESSION_DIR, file)
            with open(session_file, 'r') as f:
                data = json.load(f)
                sessions.append({
                    "id": session_id,
                    "timestamp": data.get("timestamp", ""),
                    "preview": data.get("messages", [])[0]["content"] if data.get("messages") else "Empty session"
                })
    
    logger.info(f"Found {len(sessions)} saved sessions")
    return sorted(sessions, key=lambda x: x["timestamp"], reverse=True)

def export_to_pdf(messages: list) -> str:
    """Export chat to PDF and return as base64"""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    # Add title
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, txt="AI Mentor Chat Export", ln=True, align='C')
    pdf.ln(10)
    
    # Add timestamp
    pdf.set_font("Arial", 'I', 10)
    pdf.cell(200, 10, txt=f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True)
    pdf.ln(10)
    
    # Add messages
    pdf.set_font("Arial", size=12)
    for msg in messages:
        role = "You" if msg["role"] == "user" else "AI Mentor"
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(200, 10, txt=role, ln=True)
        pdf.set_font("Arial", size=12)
        pdf.multi_cell(0, 10, txt=msg["content"])
        pdf.ln(5)
    
    # Save to memory
    pdf_output = pdf.output(dest="S").encode("latin1")
    b64_pdf = base64.b64encode(pdf_output).decode()
    return b64_pdf

def export_to_markdown(messages: list) -> str:
    """Export chat to Markdown and return as string"""
    md = "# AI Mentor Chat Export\n\n"
    md += f"*Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n\n"
    
    for msg in messages:
        role = "**You**" if msg["role"] == "user" else "**AI Mentor**"
        md += f"### {role}\n\n"
        md += f"{msg['content']}\n\n"
        md += "---\n\n"
    
    return md

# ========== PAGE CONFIG ==========
st.set_page_config(
    page_title="AI Mentor Hub",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ========== LOAD STATIC RESOURCES ==========
# Simplified approach - use inline CSS instead of loading external files

# Debug information
static_dir = os.path.join(os.path.dirname(__file__), "static")
print(f"Static directory exists at: {static_dir}, exists: {os.path.exists(static_dir)}")

# Use only basic styling to avoid JavaScript errors
st.markdown("""
<style>
/* Basic styling */
body {
    color: #ffffff;
    background-color: #1e1e2e;
}

/* Headers */
h1, h2, h3 {
    color: #00ffff;
}
</style>
""", unsafe_allow_html=True)

# Use Streamlit's native components instead of custom HTML
st.title("AI Mentor Hub")
# ========== SESSION STATE INITIALIZATION ==========
if "messages" not in st.session_state:
    st.session_state.messages = []
    logger.info("Initialized empty messages list in session state")

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
    logger.info(f"Generated new session ID: {st.session_state.session_id}")

if "mode" not in st.session_state:
    st.session_state.mode = "Hackathon Mentor"
    logger.info("Set default mentor mode: Hackathon Mentor")

if "puzzle_mode" not in st.session_state:
    st.session_state.puzzle_mode = False
    logger.info("Puzzle mode initialized as disabled")

# ========== CUSTOM CSS ==========
st.markdown(
    """
    <style>
    /* Critical styles that need to be inline */
    /* Global Theme - Cyberpunk Neon */
    :root {
        --primary-color: #0ff;
        --secondary-color: #f0f;
        --bg-color: #0a0a0a;
        --text-color: #fff;
        --accent-color: #ff0;
        --card-bg: rgba(20, 20, 30, 0.7);
        --sidebar-bg: rgba(15, 15, 25, 0.9);
    }
    
    /* Main Background */
    .stApp {
        background: linear-gradient(45deg, var(--bg-color), #1a1a2e);
        color: var(--text-color);
    }
    
    /* Add Neon Grid Effect */
    .stApp::before {
        content: "";
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: 
            linear-gradient(var(--bg-color) 1px, transparent 1px),
            linear-gradient(90deg, var(--bg-color) 1px, transparent 1px);
        background-size: 40px 40px;
        background-position: center center;
        opacity: 0.15;
        z-index: -1;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: var(--sidebar-bg);
        border-right: 1px solid var(--primary-color);
        box-shadow: 0 0 15px rgba(0, 255, 255, 0.3);
    }
    
    /* Headers */
    h1, h2, h3 {
        color: var(--primary-color);
        text-shadow: 0 0 5px var(--primary-color), 0 0 10px var(--primary-color);
        font-family: 'Orbitron', sans-serif;
    }
    
    /* Chat Container */
    .chat-container {
        background-color: var(--card-bg);
        border-radius: 15px;
        padding: 20px;
        border: 1px solid var(--primary-color);
        box-shadow: 0 0 10px rgba(0, 255, 255, 0.2);
        font-family: var(--font-primary);
    }
    
    /* Chat Messages */
    .stChatMessage {
        border-radius: 15px;
        padding: 12px 16px;
        margin: 10px 0;
        font-size: 15px;
        line-height: var(--line-height-normal);
        box-shadow: 0 2px 5px rgba(0, 0, 0, 0.2);
        font-family: var(--font-primary);
        font-weight: var(--font-weight-regular);
    }
    
    /* User Message */
    .stChatMessage.user {
        background: linear-gradient(135deg, #9333ea, #4f46e5);
        color: white;
        border-top-right-radius: 0;
        margin-left: 20%;
        border: 1px solid #6366f1;
    }
    
    /* Bot Message */
    .stChatMessage.assistant {
        background: linear-gradient(135deg, #1e293b, #0f172a);
        color: #e2e8f0;
        border-top-left-radius: 0;
        margin-right: 20%;
        border: 1px solid var(--primary-color);
    }
    
    /* Responsive chat messages */
    @media screen and (max-width: 768px) {
        .stChatMessage.user {
            margin-left: 10%;
        }
        
        .stChatMessage.assistant {
            margin-right: 10%;
        }
    }
    
    @media screen and (max-width: 576px) {
        .stChatMessage.user {
            margin-left: 5%;
            font-size: 14px;
            padding: 10px 12px;
        }
        
        .stChatMessage.assistant {
            margin-right: 5%;
            font-size: 14px;
            padding: 10px 12px;
        }
    }
    
    /* Buttons */
    button, .stButton>button, .stDownloadButton>button {
        border-radius: 8px !important;
        background: linear-gradient(90deg, var(--primary-color), #00ccff) !important;
        color: black !important;
        font-family: var(--font-display) !important;
        font-weight: var(--font-weight-medium) !important;
        border: none !important;
        padding: 8px 16px !important;
        transition: all 0.3s ease !important;
        text-transform: uppercase !important;
        letter-spacing: 1px !important;
        box-shadow: 0 0 10px rgba(0, 255, 255, 0.5) !important;
    }
    
    /* Responsive buttons */
    @media screen and (max-width: 768px) {
        button, .stButton>button, .stDownloadButton>button {
            padding: 6px 12px !important;
            font-size: 0.9rem !important;
        }
    }
    
    @media screen and (max-width: 576px) {
        button, .stButton>button, .stDownloadButton>button {
            padding: 5px 10px !important;
            font-size: 0.8rem !important;
            letter-spacing: 0.5px !important;
        }
        
        /* Stack buttons on small screens */
        .stHorizontal > div > button {
            margin: 4px 0 !important;
            width: 100% !important;
        }
    }
    
    button:hover, .stButton>button:hover, .stDownloadButton>button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 0 15px rgba(0, 255, 255, 0.8) !important;
    }
    
    /* Quick Action Buttons */
    .quick-action {
        background: linear-gradient(90deg, #3b0764, #4c1d95) !important;
        border: 1px solid var(--secondary-color) !important;
        box-shadow: 0 0 10px rgba(240, 0, 255, 0.5) !important;
    }
    
    .quick-action:hover {
        box-shadow: 0 0 15px rgba(240, 0, 255, 0.8) !important;
    }
    
    /* Input Box */
    .stTextInput>div>div>input {
        border-radius: 8px;
        background-color: rgba(30, 30, 40, 0.6);
        color: white;
        font-family: var(--font-primary);
        font-weight: var(--font-weight-regular);
        border: 1px solid var(--primary-color);
        padding: 12px;
        box-shadow: 0 0 10px rgba(0, 255, 255, 0.2);
    }
    
    /* Toggle Switch */
    .stCheckbox {
        accent-color: var(--primary-color);
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        font-family: var(--font-display);
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: var(--card-bg);
        border-radius: 8px 8px 0 0;
        padding: 8px 16px;
        border: 1px solid var(--primary-color);
        border-bottom: none;
        font-family: var(--font-display);
        font-weight: var(--font-weight-medium);
        letter-spacing: 0.5px;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: rgba(0, 255, 255, 0.1);
        border-color: var(--primary-color);
        color: var(--primary-color);
        font-weight: var(--font-weight-bold);
    }
    
    /* Option Menu */
    .nav-link {
        background-color: var(--card-bg) !important;
        color: var(--text-color) !important;
        border: 1px solid transparent !important;
        transition: all 0.3s ease !important;
    }
    
    .nav-link:hover {
        border-color: var(--primary-color) !important;
        box-shadow: 0 0 10px rgba(0, 255, 255, 0.3) !important;
    }
    
    .nav-link.active {
        background: linear-gradient(90deg, rgba(0, 255, 255, 0.2), rgba(0, 255, 255, 0.1)) !important;
        border-color: var(--primary-color) !important;
        color: var(--primary-color) !important;
        box-shadow: 0 0 15px rgba(0, 255, 255, 0.4) !important;
    }
    
    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: var(--bg-color);
    }
    
    ::-webkit-scrollbar-thumb {
        background: var(--primary-color);
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: var(--secondary-color);
    }
    
    /* Glowing Text Effect */
    .glow-text {
        color: var(--primary-color);
        text-shadow: 0 0 5px var(--primary-color), 0 0 10px var(--primary-color);
    }
    
    /* Card Container */
    .card-container {
        background-color: var(--card-bg);
        border-radius: var(--border-radius-md);
        padding: 20px;
        border: var(--card-border);
        box-shadow: var(--shadow-md);
        transition: var(--transition-normal);
        position: relative;
        overflow: hidden;
        z-index: 1;
    }
    
    .card-container:hover {
        transform: translateY(-5px);
        border: var(--card-hover-border);
        box-shadow: var(--card-hover-glow);
    }
    
    .card-container::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: linear-gradient(135deg, rgba(0, 255, 255, 0.1), transparent);
        opacity: 0;
        z-index: -1;
        transition: var(--transition-normal);
    }
    
    .card-container:hover::before {
        opacity: 1;
    }
    
    /* Colored Header */
    [data-testid="stHeader"] {
        background: linear-gradient(90deg, var(--primary-color), var(--secondary-color));
        height: 3px !important;
    }
    
    /* Import Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;600;700&display=swap');
    </style>
    """,
    unsafe_allow_html=True
)

# ========== ENHANCED PARALLAX BACKGROUND ==========
# Add enhanced parallax background with tech/AI themed images
st.markdown(
    """
    <div class="parallax-bg parallax-layer-1"></div>
    <div class="parallax-bg parallax-layer-2"></div>
    <div class="parallax-bg parallax-layer-3"></div>
    <div class="parallax-bg parallax-layer-4"></div>
    
    <style>
    /* Floating Particles Animation */
    .stApp::after {
        content: '';
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        pointer-events: none;
        background-image: 
            radial-gradient(circle at 10% 20%, rgba(0, 255, 255, 0.3) 1px, transparent 1px),
            radial-gradient(circle at 50% 50%, rgba(0, 255, 255, 0.2) 2px, transparent 2px),
            radial-gradient(circle at 80% 30%, rgba(0, 255, 255, 0.3) 1px, transparent 1px),
            radial-gradient(circle at 30% 70%, rgba(240, 0, 255, 0.2) 2px, transparent 2px),
            radial-gradient(circle at 70% 80%, rgba(240, 0, 255, 0.3) 1px, transparent 1px);
        background-size: 100px 100px;
        animation: floatingParticles 15s linear infinite;
        z-index: -1;
    }
    
    @keyframes floatingParticles {
        0% { background-position: 0% 0%; }
        100% { background-position: 100% 100%; }
    }
    
    /* Glowing Border Animation */
    .chat-container::before {
        content: '';
        position: absolute;
        top: -2px;
        left: -2px;
        right: -2px;
        bottom: -2px;
        background: linear-gradient(45deg, var(--primary-color), var(--secondary-color), var(--accent-color), var(--primary-color));
        background-size: 400% 400%;
        z-index: -1;
        border-radius: 17px;
        animation: glowingBorder 10s ease infinite;
    }
    
    @keyframes glowingBorder {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ========== SIDEBAR NAVIGATION ==========
with st.sidebar:
    st.markdown("<h1 class='glow-text'>🚀 AI Mentor Hub</h1>", unsafe_allow_html=True)
    
    # Load lottie animation
    lottie_url = "https://assets5.lottiefiles.com/packages/lf20_kkflmtur.json"  # Robot animation
    lottie_json = load_lottie_url(lottie_url)
    if lottie_json:
        st_lottie(lottie_json, height=200, key="sidebar_animation")
    
    # Navigation menu with icons
    selected = option_menu(
        menu_title=None,
        options=["💬 Chat", "⚙️ Settings", "📚 History", "ℹ️ About"],
        icons=["chat-dots-fill", "gear-fill", "clock-history", "info-circle-fill"],
        menu_icon="cast",
        default_index=0,
        orientation="vertical",
    )
    
    # Mode selection
    if selected in ["💬 Chat", "⚙️ Settings"]:
        st.markdown("### 🤖 Mentor Mode")
        mode = st.radio(
            "Select your mentor:",
            ["Hackathon Mentor", "Startup Pitch Coach", "Career Advisor"],
            index=["Hackathon Mentor", "Startup Pitch Coach", "Career Advisor"].index(st.session_state.mode)
        )
        if mode != st.session_state.mode:
            logger.info(f"Mentor mode changed from {st.session_state.mode} to {mode}")
            st.session_state.mode = mode
    
    # Puzzle mode toggle
    if selected == "⚙️ Settings":
        st.markdown("### 🧩 Puzzle Mode")
        puzzle_mode = st.toggle("Reverse Text", st.session_state.puzzle_mode)
        if puzzle_mode != st.session_state.puzzle_mode:
            st.session_state.puzzle_mode = puzzle_mode
            st.rerun()
    
    # Clear chat button
    if selected in ["💬 Chat", "⚙️ Settings"]:
        if st.button("🧹 Clear Chat"):
            st.session_state.messages = []
            st.rerun()

# ========== MAIN CONTENT ==========
if selected == "💬 Chat":
    # Main chat interface with enhanced styling
    st.markdown(f"<h1 class='glow-text pulse'>Your {st.session_state.mode} 🤖</h1>", unsafe_allow_html=True)
    
    # Display AI brain visualization
    ai_brain_svg_path = os.path.join(os.path.dirname(__file__), "static", "images", "ai_brain.svg")
    if os.path.exists(ai_brain_svg_path):
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            with open(ai_brain_svg_path, "r") as f:
                svg_content = f.read()
                st.markdown(f"<div class='ai-brain-container'>{svg_content}</div>", unsafe_allow_html=True)
    
    # Enhanced chat container with smooth scrolling
    with stylable_container(
        key="chat_container",
        css_styles="""{
            background-color: var(--card-bg);
            border-radius: var(--border-radius-lg);
            padding: 20px;
            border: 1px solid var(--primary-color);
            box-shadow: var(--shadow-md);
            position: relative;
            overflow: hidden;
            transition: var(--transition-normal);
            scroll-behavior: smooth;
            max-height: 70vh;
            overflow-y: auto;
        }"""
    ):
        # Quick action buttons with enhanced styling
        st.markdown("<div class='quick-actions-container fade-in'>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🚀 Generate Pitch", use_container_width=True, key="pitch_btn", help="Generate a compelling startup pitch"):
                prompt = "Generate a compelling startup pitch for a tech innovation."
                logger.info("Quick action: Generate Pitch button clicked")
                st.session_state.messages.append({"role": "user", "content": prompt})
                logger.info("Added pitch generation prompt to chat history")
                
                # Custom loading animation
                with st.spinner("Generating pitch..."):
                    st.markdown("""
                    <div class="loading-container fade-in">
                        <div class="loading-dot"></div>
                        <div class="loading-dot"></div>
                        <div class="loading-dot"></div>
                        <span class="loading-text">Generating pitch...</span>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    logger.info("Requesting AI response for pitch generation")
                    response = get_chat_response(prompt, st.session_state.mode)
                    if st.session_state.puzzle_mode:
                        response = reverse_text(response)
                        logger.info("Applied puzzle mode to AI response")
                    st.session_state.messages.append({"role": "assistant", "content": response})
                    logger.info("Added AI pitch response to chat history")
                st.rerun()
        
        with col2:
            if st.button("💡 Brainstorm Ideas", use_container_width=True, key="ideas_btn", help="Generate innovative project ideas"):
                prompt = "Brainstorm 5 innovative hackathon project ideas."
                logger.info("Quick action: Brainstorm Ideas button clicked")
                st.session_state.messages.append({"role": "user", "content": prompt})
                logger.info("Added brainstorming prompt to chat history")
                
                # Custom loading animation
                with st.spinner("Brainstorming ideas..."):
                    st.markdown("""
                    <div class="loading-container fade-in">
                        <div class="loading-dot"></div>
                        <div class="loading-dot"></div>
                        <div class="loading-dot"></div>
                        <span class="loading-text">Brainstorming ideas...</span>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    logger.info("Requesting AI response for idea brainstorming")
                    response = get_chat_response(prompt, st.session_state.mode)
                    if st.session_state.puzzle_mode:
                        response = reverse_text(response)
                        logger.info("Applied puzzle mode to AI response")
                    st.session_state.messages.append({"role": "assistant", "content": response})
                    logger.info("Added AI brainstorming response to chat history")
                st.rerun()
        
        with col3:
            if st.button("📝 Summarize Notes", use_container_width=True, key="summary_btn", help="Summarize the conversation"):
                logger.info("Quick action: Summarize Notes button clicked")
                if len(st.session_state.messages) > 0:
                    prompt = f"Summarize the following conversation: {str(st.session_state.messages)}"
                    st.session_state.messages.append({"role": "user", "content": "Please summarize our conversation so far."})
                    logger.info("Added summarization prompt to chat history")
                    
                    # Custom loading animation
                    with st.spinner("Summarizing conversation..."):
                        st.markdown("""
                        <div class="loading-container fade-in">
                            <div class="loading-dot"></div>
                            <div class="loading-dot"></div>
                            <div class="loading-dot"></div>
                            <span class="loading-text">Summarizing conversation...</span>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        logger.info("Requesting AI response for conversation summarization")
                        response = get_chat_response(prompt, st.session_state.mode)
                        if st.session_state.puzzle_mode:
                            response = reverse_text(response)
                            logger.info("Applied puzzle mode to AI response")
                        st.session_state.messages.append({"role": "assistant", "content": response})
                        logger.info("Added AI summarization response to chat history")
                    st.rerun()
                else:
                    logger.warning("Attempted to summarize empty conversation")
                    st.warning("No conversation to summarize yet.")
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Display chat messages with enhanced styling and animations
        st.markdown("<div class='messages-container' id='messages-container'>", unsafe_allow_html=True)
        for i, msg in enumerate(st.session_state.messages):
            # Add animation class based on message index for staggered appearance
            animation_delay = min(i * 0.1, 1.0)  # Cap the delay at 1 second
            animation_class = f"fade-in" if i > len(st.session_state.messages) - 3 else ""
            
            if msg["role"] == "user":
                st.markdown(f"<div class='message-wrapper {animation_class}' style='animation-delay: {animation_delay}s;'>", unsafe_allow_html=True)
                message(sanitize_unicode(msg["content"]), is_user=True, key=f"user_message_{i}")
                st.markdown("</div>", unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='message-wrapper {animation_class}' style='animation-delay: {animation_delay}s;'>", unsafe_allow_html=True)
                message(sanitize_unicode(msg["content"]), key=f"assistant_message_{i}")
                st.markdown("</div>", unsafe_allow_html=True)
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Auto-scroll script to ensure newest messages are visible
        if st.session_state.messages:
            st.markdown("""
            <script>
                function scrollToBottom() {
                    const chatContainer = document.querySelector('[data-testid="stVerticalBlock"]');
                    if (chatContainer) {
                        chatContainer.scrollTop = chatContainer.scrollHeight;
                    }
                }
                // Attempt to scroll after the page loads and after a short delay
                window.addEventListener('load', scrollToBottom);
                setTimeout(scrollToBottom, 500);
            </script>
            """, unsafe_allow_html=True)
        
        # Enhanced chat input with better styling
        st.markdown("<div class='chat-input-container fade-in'>", unsafe_allow_html=True)
        user_input = st.text_input("💬 Ask your mentor:", key="user_input", placeholder="Type your message here...")
        
        col1, col2 = st.columns([5, 1])
        with col1:
            send_pressed = st.button("Send Message", use_container_width=True, key="send_button")
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Process user input with enhanced animations
        if send_pressed and user_input:
            logger.info(f"User message received: {user_input[:50]}..." if len(user_input) > 50 else f"User message received: {user_input}")
            st.session_state.messages.append({"role": "user", "content": user_input})
            logger.info("Added user message to chat history")
            
            # Custom thinking animation
            with st.spinner("Thinking..."):
                st.markdown("""
                <div class="loading-container fade-in">
                    <div class="loading-dot"></div>
                    <div class="loading-dot"></div>
                    <div class="loading-dot"></div>
                    <span class="loading-text">Thinking...</span>
                </div>
                """, unsafe_allow_html=True)
                
                logger.info(f"Requesting AI response using {st.session_state.mode} mode")
                response = get_chat_response(user_input, st.session_state.mode)
                
                # Apply puzzle mode if enabled
                if st.session_state.puzzle_mode:
                    logger.info("Applying puzzle mode (text reversal) to AI response")
                    response = reverse_text(response)
                
                st.session_state.messages.append({"role": "assistant", "content": response})
                logger.info("Added AI response to chat history")
            
            # Save session
            save_session(st.session_state.session_id, st.session_state.messages)
            logger.info(f"Saved chat session with ID: {st.session_state.session_id}")
            
            st.rerun()

elif selected == "⚙️ Settings":
    st.markdown("<h1 class='glow-text pulse'>⚙️ Settings</h1>", unsafe_allow_html=True)
    
    with stylable_container(key="settings_container", css_styles="""{
        background-color: var(--card-bg);
        border-radius: var(--border-radius-lg);
        padding: 20px;
        border: 1px solid var(--primary-color);
        box-shadow: var(--shadow-md);
        position: relative;
        overflow: hidden;
        transition: var(--transition-normal);
    }"""):
        # Enhanced export section with card layout
        st.markdown("<div class='settings-section fade-in'>", unsafe_allow_html=True)
        st.markdown("<h3 class='settings-header glow-text'>📤 Export Conversation</h3>", unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📄 Export as PDF", use_container_width=True, help="Save conversation as PDF document"):
                if st.session_state.messages:
                    # Show loading animation
                    st.markdown("""
                    <div class="loading-container fade-in">
                        <div class="loading-dot"></div>
                        <div class="loading-dot"></div>
                        <div class="loading-dot"></div>
                        <span class="loading-text">Generating PDF...</span>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    b64_pdf = export_to_pdf(st.session_state.messages)
                    href = f'<a href="data:application/pdf;base64,{b64_pdf}" download="ai_mentor_chat.pdf" class="download-link">Download PDF</a>'
                    st.markdown(href, unsafe_allow_html=True)
                else:
                    st.warning("No conversation to export.")
        
        with col2:
            if st.button("📝 Export as Markdown", use_container_width=True, help="Save conversation as Markdown file"):
                if st.session_state.messages:
                    # Show loading animation
                    st.markdown("""
                    <div class="loading-container fade-in">
                        <div class="loading-dot"></div>
                        <div class="loading-dot"></div>
                        <div class="loading-dot"></div>
                        <span class="loading-text">Generating Markdown...</span>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    md_content = export_to_markdown(st.session_state.messages)
                    b64_md = base64.b64encode(md_content.encode()).decode()
                    href = f'<a href="data:text/markdown;base64,{b64_md}" download="ai_mentor_chat.md" class="download-link">Download Markdown</a>'
                    st.markdown(href, unsafe_allow_html=True)
                else:
                    st.warning("No conversation to export.")
        st.markdown("</div>", unsafe_allow_html=True)

elif selected == "📚 History":
    st.markdown("<h1 class='glow-text pulse'>📚 Chat History</h1>", unsafe_allow_html=True)
    
    sessions = list_sessions()
    
    if sessions:
        # Add a search box for sessions
        session_search = st.text_input("🔍 Search sessions", placeholder="Type to filter sessions...")
        
        # Filter sessions based on search term
        filtered_sessions = sessions
        if session_search:
            filtered_sessions = [s for s in sessions if session_search.lower() in s['preview'].lower() or session_search.lower() in s['timestamp'].lower()]
        
        if filtered_sessions:
            for session in filtered_sessions:
                with stylable_container(key=f"session_{session['id']}", css_styles="""{
                    background-color: var(--card-bg);
                    border-radius: 10px;
                    padding: 15px;
                    margin-bottom: 10px;
                    border: 1px solid var(--primary-color);
                    transition: all 0.3s ease;
                    box-shadow: 0 0 8px rgba(0, 255, 255, 0.15);
                }"""):
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        timestamp = datetime.fromisoformat(session["timestamp"]).strftime("%Y-%m-%d %H:%M")
                        st.markdown(f"<span class='session-date'>📅 {timestamp}</span>", unsafe_allow_html=True)
                        st.markdown(f"<div class='session-preview'>{session['preview'][:100]}...</div>", unsafe_allow_html=True)
                    
                    with col2:
                        if st.button("📂 Load", key=f"load_{session['id']}", help="Load this conversation"):
                            # Show loading animation
                            st.markdown("""
                            <div class="loading-container fade-in">
                                <div class="loading-dot"></div>
                                <div class="loading-dot"></div>
                                <div class="loading-dot"></div>
                                <span class="loading-text">Loading session...</span>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            st.session_state.messages = load_session(session["id"])
                            st.session_state.session_id = session["id"]
                            st.rerun()
        else:
            st.info("No matching sessions found.")
    else:
        st.info("No saved chat sessions found.")

elif selected == "ℹ️ About":
    st.markdown("<h1 class='glow-text pulse'>ℹ️ About AI Mentor Hub</h1>", unsafe_allow_html=True)
    
    with stylable_container(key="about_container", css_styles="""{
        background-color: var(--card-bg);
        border-radius: var(--border-radius-lg);
        padding: 20px;
        border: 1px solid var(--primary-color);
        box-shadow: var(--shadow-md);
        position: relative;
        overflow: hidden;
        transition: var(--transition-normal);
    }"""):
        # Create a more visually appealing about section with cards
        st.markdown("<div class='about-section fade-in'>", unsafe_allow_html=True)
        
        # Welcome section with enhanced styling
        st.markdown("""
        <div class='feature-card'>
        <h2 class='glow-text'>Welcome to AI Mentor Hub! 🚀</h2>
        <p class='intro-text'>This futuristic chatbot application is designed to provide mentorship in three key areas:</p>
        <ul class='mentor-list'>
            <li><strong>Hackathon Mentor</strong>: Get guidance for your hackathon projects, from ideation to implementation.</li>
            <li><strong>Startup Pitch Coach</strong>: Perfect your startup pitch with expert advice on presentation and content.</li>
            <li><strong>Career Advisor</strong>: Navigate your tech career path with personalized guidance.</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)
        
        # Features card with enhanced styling
        st.markdown("""
        <div class='feature-card' style='animation-delay: 0.2s;'>
        <h3 class='glow-text'>✨ Features</h3>
        <div class='features-grid'>
            <div class='feature-item'>
                <span class='feature-icon'>🤖</span>
                <p>Multiple Mentor Modes</p>
            </div>
            <div class='feature-item'>
                <span class='feature-icon'>🧩</span>
                <p>Puzzle Mode</p>
            </div>
            <div class='feature-item'>
                <span class='feature-icon'>⚡</span>
                <p>Quick Actions</p>
            </div>
            <div class='feature-item'>
                <span class='feature-icon'>📤</span>
                <p>Export Options</p>
            </div>
            <div class='feature-item'>
                <span class='feature-icon'>📚</span>
                <p>Session History</p>
            </div>
            <div class='feature-item'>
                <span class='feature-icon'>🎨</span>
                <p>Futuristic UI</p>
            </div>
        </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Future improvements with enhanced styling
        st.markdown("""
        <div class='feature-card' style='animation-delay: 0.4s;'>
        <h3 class='glow-text'>🔮 Future Improvements</h3>
        <div class='coming-soon-features'>
            <div class='coming-soon-feature'>
                <span class='feature-icon'>🎤</span>
                <p>Voice input/output capabilities</p>
            </div>
            <div class='coming-soon-feature'>
                <span class='feature-icon'>👤</span>
                <p>Custom avatars for different mentor personas</p>
            </div>
            <div class='coming-soon-feature'>
                <span class='feature-icon'>🌐</span>
                <p>WebGL-based 3D models and environments</p>
            </div>
            <div class='coming-soon-feature'>
                <span class='feature-icon'>📊</span>
                <p>Integration with project management tools</p>
            </div>
            <div class='coming-soon-feature'>
                <span class='feature-icon'>💻</span>
                <p>Code snippet generation and analysis</p>
            </div>
        </div>
        </div>
        """, unsafe_allow_html=True)
        
        # External resources with enhanced iframe
        st.markdown("""
        <div class='feature-card' style='animation-delay: 0.6s;'>
        <h3 class='glow-text'>🌐 External Resources</h3>
        <p>Check out this interactive demo:</p>
        <div class='resource-container'>
            <div style="border: 2px solid var(--primary-color); border-radius: 10px; overflow: hidden; margin: 20px 0; box-shadow: 0 0 15px rgba(0, 255, 255, 0.4);">
                <iframe src="https://streamlit.io/" width="100%" height="400" frameborder="0" scrolling="yes" class="resource-iframe"></iframe>
            </div>
        </div>
        <p class="built-with">Built with ❤️ using Python and Streamlit</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("</div>", unsafe_allow_html=True)

# Create sessions directory if it doesn't exist
if not os.path.exists(SESSION_DIR):
    os.makedirs(SESSION_DIR)
