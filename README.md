# 📄 AI-ассистент для анализа NDA

Веб-приложение для автоматического анализа договоров о неразглашении (NDA) с использованием YandexGPT.

## 🚀 Возможности

- 📎 **Загрузка PDF** — извлекает текст из договора.
- ✍️ **Ручной ввод текста** — если нет PDF-файла.
- 🧠 **AI-анализ** — выделяет стороны, сроки, суммы и риски.
- 📊 **Красивый интерфейс** на Streamlit.
- 💾 **Сохранение результата** в JSON.

## Технологии

- Python 3.12
- Streamlit
- YandexGPT API
- pypdf (извлечение текста из PDF)
- python-dotenv

##  Установка и запуск

```bash
# Клонируем репозиторий
git clone https://github.com/shamilovshamil793-wq/nda_analyzer.git
cd nda_analyzer

# Создаём виртуальное окружение
python3 -m venv venv
source venv/bin/activate

# Устанавливаем зависимости
pip install -r requirements.txt
