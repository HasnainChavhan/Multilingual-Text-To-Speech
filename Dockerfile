FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -m appuser
COPY kira_update.py tts_core.py ./
COPY .streamlit/config.toml .streamlit/config.toml
USER appuser
EXPOSE 8501
CMD ["streamlit","run","kira_update.py","--server.address=0.0.0.0","--server.port=8501","--server.headless=true"]
