# Joy Bridge server — Docker 이미지 (Windows · NAS · 클라우드 · 어느 리눅스든)
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 TZ=Asia/Seoul
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -u 1000 -m joy
COPY . .
# 가상환경 경로를 쓰는 스크립트와 호환
RUN mkdir -p .venv/bin data secrets logs && ln -s /usr/local/bin/python .venv/bin/python \
 && ln -s /usr/local/bin/uvicorn .venv/bin/uvicorn && chown -R joy:joy /app
USER joy
EXPOSE 8077
CMD ["python", "-m", "assistant.main"]
