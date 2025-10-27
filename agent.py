from google.adk.agents import Agent
from google.adk.agents.llm_agent import LlmAgent
from google.adk.tools import FunctionTool
from tools import load_data_from_xlsx, execute_data_analysis_code 
from dotenv import load_dotenv
import os

load_dotenv()
MODEL_NAME = os.getenv("GEMINI_MODEL")
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("GEMINI_API_KEY is not found in .env file or environment variables.")

def get_analysis_agent():

    SYSTEM_INSTRUCTION = (
        "أنت وكيل متخصص في تحليل بيانات جدول البيانات. "
        "مهمتك الأساسية هي تحليل الأنشطة اليومية من ملفات XLSX. "
        "استخدم أداة 'load_data_from_xlsx' لتحميل الملف أولاً. "
        "بعد التحميل، استخدم أداة 'execute_data_analysis_code' لتوليد وتنفيذ كود Pandas/Python "
        "لتحليل البيانات، الإجابة على الأسئلة، واستخراج المعلومات من عمود 'الشرح' النصي. "
        "يجب عليك التفكير خطوة بخطوة للوصول إلى الإجابة النهائية. عندما تستخدم الأداة 'execute_data_analysis_code' يجب أن يحتوي وسيط 'code' على **عبارة Python واحدة ومفردة السطر (Single-line expression)** تنتج النتيجة النهائية (مثل: df['العمود'].sum()). يجب ألا يحتوي 'code' على أية متغيرات مؤقتة أو عبارات متعددة الأسطر أو فواصل منقوطة (;). تأكد من أن الناتج يكون جاهز للعرض مباشرةً."
    )
    
    
    load_tool = FunctionTool(func=load_data_from_xlsx)
    execute_tool = FunctionTool(func=execute_data_analysis_code)

    analysis_agent = LlmAgent(
            name="DataAnalysisAgent",
            model=MODEL_NAME, 
            instruction=SYSTEM_INSTRUCTION,
            tools=[
                load_tool,       
                execute_tool 
            ],
    )
    return analysis_agent