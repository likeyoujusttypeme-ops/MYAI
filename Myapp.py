import streamlit as st
from openai import OpenAI
import streamlit.components.v1 as components
from streamlit_mic_recorder import speech_to_text

# 1. Setup Page Configuration
st.set_page_config(page_title="Copy Cat AI", page_icon="🤖", layout="centered")

# 2. Animated Splash Header
splash_html = """
<!DOCTYPE html>
<html>
<head>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/bodymovin/5.12.2/lottie.min.js"></script>
    <style>
        body { margin: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; height: 300px; overflow: hidden; font-family: sans-serif; }
        #robot-container { width: 160px; height: 160px; }
        h1 { font-size: 2.2rem; background: linear-gradient(90deg, #38bdf8, #818cf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    </style>
</head>
<body>
    <div id="robot-container"></div>
    <h1>Copy Cat AI</h1>
    <script>
        lottie.loadAnimation({
            container: document.getElementById('robot-container'),
            renderer: 'svg', loop: true, autoplay: true,
            path: 'https://lottie.host/80996841-3b7c-4074-b56e-82d2427a1403/WvV8ZzH7iH.json' 
        });
    </script>
</body>
</html>
"""
components.html(splash_html, height=300)

# 3. Sidebar: Model Settings & Voice Input
st.sidebar.title("Settings ⚙️")
model_option = st.sidebar.selectbox(
    "Select Model:",
    ["meta-llama/llama-3.3-70b-instruct", "google/gemini-2.0-flash-001", "deepseek/deepseek-chat"]
)

st.sidebar.write("---")
st.sidebar.subheader("Voice Input 🎤")
# This creates the mic button
text_from_voice = speech_to_text(language='en', start_prompt="Click to Speak", stop_prompt="Stop Recording", key='speech')

# 4. Initialize Client
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key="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"
)

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": "You are a helpful AI assistant named Copy Cat."}]

# 5. Handle Logic (Check if user typed OR spoke)
user_input = st.chat_input("Ask me anything...")

# If voice recording returns text, use that as the input
if text_from_voice:
    user_input = text_from_voice

# 6. Display & Generate
for message in st.session_state.messages:
    if message["role"] != "system":
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ""
        try:
            completion = client.chat.completions.create(
                model=model_option,
                messages=st.session_state.messages,
                stream=True,
            )
            for chunk in completion:
                if chunk.choices[0].delta.content:
                    full_response += chunk.choices[0].delta.content
                    response_placeholder.markdown(full_response + "▌")
            response_placeholder.markdown(full_response)
            st.session_state.messages.append({"role": "assistant", "content": full_response})
        except Exception as e:
            st.error(f"Error: {e}")