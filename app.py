import streamlit as st
import os
import asyncio 
from agent import get_analysis_agent 
from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types 


DATA_FILE_PATH = "data.xlsx"
APP_NAME = "agents" 
USER_ID = "streamlit_user"
SESSION_ID = "chat_session"


load_dotenv()


st.set_page_config(page_title="وكيل تحليل بيانات XLSX (ADK)")
st.title("وكيل تحليل بيانات XLSX 📈")

if not os.getenv("GEMINI_API_KEY"):
    st.error("الرجاء التأكد من وجود قيمة للمفتاح 'GEMINI_API_KEY' في ملف .env")
    st.stop()

@st.cache_resource
def initialize_agent():
    
    llm_agent = get_analysis_agent()
    session_service = InMemorySessionService()
    runner = Runner(agent=llm_agent, app_name=APP_NAME, session_service=session_service)
    return runner

def create_content(text: str) -> types.Content:
    return types.Content(role='user', parts=[types.Part(text=text)])

def create_session_sync(runner: Runner):
    async def session_creator():
        return await runner.session_service.create_session(
            app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID
        )
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        return loop.run_until_complete(session_creator())
    except Exception as e:
        st.error(f"Failed to initialize asynchronous session: {e}")
        return None

def run_agent_sync(runner: Runner, user_prompt: str) -> str:
    async def agent_call():
        content = create_content(user_prompt)
        events = runner.run_async(user_id=USER_ID, session_id=SESSION_ID, new_message=content)
        final_response_text = ""
        async for event in events:
            if event.is_final_response() and event.content:
                for part in event.content.parts:
                    if part.text:
                        final_response_text = part.text
                        break
                if final_response_text:
                    break
        return final_response_text

    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        return loop.run_until_complete(agent_call())
    except Exception as e:
        raise e

if "messages" not in st.session_state:
    st.session_state.messages = []
if "file_loaded" not in st.session_state:
    st.session_state.file_loaded = False
if "runner" not in st.session_state:
    st.session_state.runner = initialize_agent()
    
if "session" not in st.session_state or st.session_state.session is None:
    st.session_state.session = create_session_sync(st.session_state.runner)
    if st.session_state.session is None:
        st.stop()

if not st.session_state.file_loaded:
    if not os.path.exists(DATA_FILE_PATH):
        st.error(f"Error: The file '{DATA_FILE_PATH}' does not exist in the project folder.")
        st.stop()
    with st.spinner(f"Loading and initializing the file {DATA_FILE_PATH}..."):
        load_prompt = f"Please upload the XLSX file located in the path: {DATA_FILE_PATH}"
        try:
            final_response_text = run_agent_sync(st.session_state.runner, load_prompt)
            st.session_state.file_loaded = True
            st.session_state.messages.append({"role": "assistant", "content": final_response_text})
            st.success(f"The file '{DATA_FILE_PATH}' has been uploaded successfully! You can now ask your questions.")
            st.rerun()
        except Exception as e:
            st.error(f"An error occurred while trying to upload the file or connect to the proxy: {e}")
            st.session_state.file_loaded = False
            st.stop()

st.info(f"يتم تحليل الملف الحالي: {DATA_FILE_PATH}")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("اطرح سؤالك التحليلي..."):
    
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.spinner("جارٍ تحليل البيانات وتوليد الرد..."):
        
        try:
            final_response_text = run_agent_sync(st.session_state.runner, prompt)
            st.session_state.messages.append({"role": "assistant", "content": final_response_text})
            with st.chat_message("assistant"):
                st.markdown(final_response_text)
                
        except Exception as e:
            st.error(f"حدث خطأ أثناء تشغيل الوكيل: {e}")