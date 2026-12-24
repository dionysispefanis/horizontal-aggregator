# Python image used by the API and all workers
FROM python:3.11-slim

# Print logs immediately, do not buffer them
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies first, so this layer is cached until requirements.txt changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code
COPY aggregator/ aggregator/