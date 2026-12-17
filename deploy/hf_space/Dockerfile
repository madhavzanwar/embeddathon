# Hugging Face Space build file. It downloads this project's code + data from the public GitHub repo
# (branch below) and then builds exactly like the repo's own Dockerfile. To update the Space after a push:
# Space Settings -> "Factory rebuild".
FROM python:3.13-slim AS src
ARG REF=claude/lucid-gauss-4mwa90
ADD https://github.com/madhavzanwar/embeddathon/archive/refs/heads/${REF}.tar.gz /src.tar.gz
RUN mkdir /src && tar -xzf /src.tar.gz -C /src --strip-components=1

FROM python:3.13-slim
RUN useradd -m -u 1000 user
WORKDIR /app
COPY --from=src /src/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --from=src /src/app ./app
COPY --from=src /src/data/corpus.jsonl /src/data/call_counts.json /src/data/crop_name_aliases.json /src/data/vectors_* /src/data/query_cache_* ./data/
COPY --from=src /src/config.json ./
RUN mkdir -p logs && chown user:user logs
USER user
ENV SUBMISSION_MODE=1
EXPOSE 7860
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
