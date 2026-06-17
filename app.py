import os
import json
import re
import tempfile
import requests
from dotenv import load_dotenv
import streamlit as st
from pypdf import PdfReader

load_dotenv()

FOLDER_ID = os.getenv("YANDEX_FOLDER_ID")
API_KEY = os.getenv("YANDEX_API_KEY")

st.set_page_config(page_title="AI Анализ NDA", page_icon="📄", layout="wide")

st.title("📄 AI-ассистент для анализа NDA")
st.markdown("Загрузите PDF-файл с договором, или вставьте текст вручную.")

def extract_text_from_pdf(pdf_file):
    """Извлекает текст из загруженного PDF с обработкой ошибок"""
    try:
        reader = PdfReader(pdf_file)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text.strip()
    except Exception as e:
        st.error(f"❌ Не удалось прочитать PDF: {str(e)}")
        return None

def analyze_nda(text: str):
    """Отправляет текст в YandexGPT и получает структурированный анализ"""
    prompt = f"""
Проанализируй следующий текст договора (NDA). Выдели ключевую информацию в формате JSON:

- parties: список сторон (кто с кем заключает)
- effective_date: дата вступления в силу (если указана)
- term: срок действия (если указан)
- amount: сумма (если упоминается)
- risks: список рисков или "красных флагов" (штрафы, ограничения, условия расторжения)
- summary: краткое саммари (1-2 предложения)

Текст договора:
{text}

Ответ должен быть строго в формате JSON.
"""

    url = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"

    body = {
        "modelUri": f"gpt://{FOLDER_ID}/yandexgpt-lite",
        "completionOptions": {
            "temperature": 0.3,
            "maxTokens": 500
        },
        "messages": [
            {"role": "system", "text": "Ты — AI-помощник для анализа юридических документов. Отвечай только в формате JSON."},
            {"role": "user", "text": prompt}
        ]
    }

    headers = {
        "Authorization": f"Api-Key {API_KEY}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(url, headers=headers, json=body, timeout=30)
        if response.status_code != 200:
            return {"error": f"API error: {response.status_code}", "detail": response.text}

        result = response.json()
        raw_answer = result["result"]["alternatives"][0]["message"]["text"]

        json_match = re.search(r'\{.*\}', raw_answer, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        else:
            return {"error": "Не удалось извлечь JSON", "raw": raw_answer}

    except Exception as e:
        return {"error": str(e)}

def display_result(data):
    """Отображает результат в красивых карточках"""
    st.subheader("📊 Результат анализа")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**🏛️ Стороны**")
        if "parties" in data and data["parties"]:
            for p in data["parties"]:
                st.write(f"- {p}")
        else:
            st.write("Не указаны")

        st.markdown("**📅 Дата вступления**")
        st.write(data.get("effective_date", "Не указана"))

        st.markdown("**⏳ Срок действия**")
        st.write(data.get("term", "Не указан"))

    with col2:
        st.markdown("**💰 Сумма**")
        st.write(data.get("amount", "Не указана"))

        st.markdown("**⚠️ Риски / Красные флаги**")
        if "risks" in data and data["risks"]:
            for r in data["risks"]:
                st.write(f"- {r}")
        else:
            st.write("Не обнаружено")

    st.markdown("---")
    st.markdown("**📌 Краткое саммари**")
    st.info(data.get("summary", "Нет данных"))

    with st.expander("📄 Показать JSON"):
        st.json(data)

    with open("nda_analysis.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

    st.success("✅ Результат сохранён в nda_analysis.json")

def main():
    tab1, tab2 = st.tabs(["📎 Загрузить PDF", "✍️ Вставить текст вручную"])

    with tab1:
        uploaded_file = st.file_uploader(
            "Выберите PDF-файл с NDA",
            type=["pdf"],
            help="Поддерживаются файлы .pdf"
        )

        if uploaded_file is not None:
            with st.spinner("🔄 Извлекаю текст из PDF..."):
                text = extract_text_from_pdf(uploaded_file)

            if text is None:
                st.error("❌ Не удалось извлечь текст из PDF. Попробуйте вставить текст вручную во вкладке 'Вставить текст вручную'.")
                return

            if not text.strip():
                st.warning("⚠️ PDF не содержит текста (возможно, это сканированная копия). Попробуйте вставить текст вручную.")
                return

            with st.expander("📄 Текст договора"):
                st.text(text[:2000] + ("..." if len(text) > 2000 else ""))

            if st.button("🔍 Проанализировать договор", key="analyze_pdf"):
                with st.spinner("🧠 AI анализирует документ..."):
                    result = analyze_nda(text)

                if "error" in result:
                    st.error(f"❌ Ошибка: {result['error']}")
                    if "raw" in result:
                        st.text_area("Ответ модели:", result["raw"])
                    return

                display_result(result)

    with tab2:
        st.markdown("Вставьте текст договора вручную:")
        manual_text = st.text_area("Текст договора", height=300, placeholder="Вставьте сюда текст NDA...")

        if st.button("🔍 Проанализировать текст", key="analyze_text"):
            if not manual_text.strip():
                st.warning("⚠️ Пожалуйста, введите текст договора.")
                return

            with st.spinner("🧠 AI анализирует документ..."):
                result = analyze_nda(manual_text)

            if "error" in result:
                st.error(f"❌ Ошибка: {result['error']}")
                if "raw" in result:
                    st.text_area("Ответ модели:", result["raw"])
                return

            display_result(result)

    with st.expander("📌 Пример договора для теста"):
        st.code("""
СОГЛАШЕНИЕ О КОНФИДЕНЦИАЛЬНОСТИ (NDA)

Настоящее Соглашение заключено между ООО «ТехноСтарт» (далее «Сторона 1») и ИП Иванов Иван Иванович (далее «Сторона 2») о неразглашении информации, полученной в ходе совместной работы над проектом «AI-Ассистент».

Срок действия соглашения: с 01.06.2025 по 31.12.2026.

Стороны обязуются не разглашать коммерческую информацию, технические данные и любые другие материалы, переданные в рамках сотрудничества.

За нарушение условий настоящего соглашения предусмотрен штраф в размере 500 000 рублей.

Настоящее Соглашение вступает в силу с момента его подписания обеими сторонами.
""")

if __name__ == "__main__":
    main()
