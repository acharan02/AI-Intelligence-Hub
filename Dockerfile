
FROM python:3.14-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PIP_NO_CACHE_DIR=1

RUN apt-get update && \
    apt-get install -y --no-install-recommends libgomp1 && \
    rm -rf /var/lib/apt/lists/*

# Install CPU-based PyTorch
RUN python -m pip install torch \
    --index-url https://download.pytorch.org/whl/cpu

# Install application dependencies
COPY requirements-docker.txt .

RUN python -m pip install -r requirements-docker.txt

# Copy application source code
COPY . .

EXPOSE 8000 8501

CMD ["python", "-m", "uvicorn", "api:app", \
     "--host", "0.0.0.0", "--port", "8000"]
