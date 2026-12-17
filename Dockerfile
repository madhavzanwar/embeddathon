FROM python:3.13-slim
# Hugging Face Spaces runs the container as uid 1000: run as that user here too, so local tests match.
RUN useradd -m -u 1000 user
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
# vectors_* (shards + meta) and query_cache_* (prepared questions) may be absent before API day: the server then
# runs word search only and says so.
COPY data/corpus.jsonl data/call_counts.json data/crop_name_aliases.json data/vectors_* data/query_cache_* ./data/
COPY config.json ./
# Every model call is logged to logs/model_calls.jsonl; the server user must be able to write it.
RUN mkdir -p logs && chown user:user logs
USER user
ENV SUBMISSION_MODE=1
EXPOSE 7860
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
