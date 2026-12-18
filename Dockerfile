# Base digest observed in the successful B7-1 candidate container CI (49048885882).
FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    AI_MODE=mock CHAT_DB_PATH=/app/data/chatbot.sqlite3 PORT=8000
WORKDIR /app
RUN groupadd --gid 10001 chatbot && useradd --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin chatbot \
    && install -d -o 10001 -g 10001 -m 0700 /app/data
COPY requirements.txt /app/requirements.txt
RUN python -m pip install --no-cache-dir -r /app/requirements.txt
COPY src/ /app/src/
COPY scripts/install_swagger_assets.py /tmp/install_swagger_assets.py
RUN python /tmp/install_swagger_assets.py /app/src/frontend/swagger-assets && rm /tmp/install_swagger_assets.py
ENV PYTHONPATH=/app/src/backend
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 CMD ["python", "-c", "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:'+os.environ.get('PORT','8000')+'/readyz', timeout=3).close()"]
CMD ["sh", "-c", "exec python -m uvicorn chatbot.app:create_app --factory --host 0.0.0.0 --port \"${PORT:-8000}\" --workers 1 --no-access-log --no-proxy-headers"]
