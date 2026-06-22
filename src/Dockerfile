FROM python:3.10-slim

RUN apt-get update && apt-get -y upgrade && apt-get clean && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
COPY mastr_mcp/ ./mastr_mcp/
COPY main.py .

RUN pip install --upgrade pip && pip install -r requirements.txt

ENV PYTHONUNBUFFERED=1

ENTRYPOINT ["python", "-u", "main.py"]
