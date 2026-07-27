FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
WORKDIR /usr/src/model

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential wget ca-certificates libgomp1 git && \
    rm -rf /var/lib/apt/lists/*

# By default install gpt4all if possible (small wrapper). If you prefer llama-cpp-python, edit requirements.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY model_server.py .
COPY README_model.md .

ENV OMP_NUM_THREADS=1
ENV MKL_NUM_THREADS=1

CMD ["python", "model_server.py"]