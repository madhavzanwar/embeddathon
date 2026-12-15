FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY data/corpus.jsonl data/vectors_meta.json data/vectors_*.npy data/call_counts.json ./data/
COPY config.json ./
ENV SUBMISSION_MODE=1
EXPOSE 7860
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
