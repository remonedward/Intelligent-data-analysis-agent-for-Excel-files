import pandas as pd

DATA_STORE = {}


def load_data_from_xlsx(file_path: str) -> str:
    global DATA_STORE
    try:
        df = pd.read_excel(file_path, header=None)
        df.columns = ['التاريخ', 'الاسم', 'الشرح', 'ملاحظات_إضافية'] 
        df = df.iloc[2:].copy()
        df['التاريخ'] = pd.to_datetime(df['التاريخ'], errors='coerce')
        df.dropna(subset=['التاريخ'], inplace=True)
        DATA_STORE['current_data'] = df
        return f"تم تحميل البيانات بنجاح من {file_path}. هيكل الأعمدة: {df.columns.tolist()}. عدد السجلات: {len(df)}. أول ٥ صفوف:\\n{df.head().to_markdown()}"
        
    except FileNotFoundError:
        return "خطأ: الملف غير موجود في المسار المحدد."
    except Exception as e:
        return f"حدث خطأ أثناء قراءة الملف: {e}"


def execute_data_analysis_code(code: str) -> str:
    global DATA_STORE
    if 'current_data' not in DATA_STORE:
        return "خطأ: لم يتم تحميل أي بيانات بعد. استخدم 'load_data_from_xlsx' أولاً."   
    df = DATA_STORE['current_data']
    cleaned_code = code.strip().replace('\n', ' ').replace('\r', ' ').strip()
    if not cleaned_code:
        return "خطأ: الوكيل أرسل كوداً فارغاً."
    try:
        exec(f"result = {cleaned_code}", {'df': df, 'pd': pd}, locals())
        result_df = locals().get('result')
        if isinstance(result_df, pd.Series):
            result_df = result_df.to_frame()
        if isinstance(result_df, pd.DataFrame):
            if result_df.index.names[0] is not None:
                result_df = result_df.reset_index()
            if len(result_df) > 50:
                result_df = result_df.head(50)
            return result_df.to_markdown()
        else:
            return f"النتيجة: {str(result_df)}"
    except Exception as e:
        return f"حدث خطأ أثناء تنفيذ الكود: {type(e).__name__}: {str(e)}"