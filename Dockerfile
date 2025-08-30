# A tiny Python base image
FROM python:3.11-slim

# --- What & Why ---
# PYTHONDONTWRITEBYTECODE=1 -> don't create .pyc files (saves space)
# PYTHONUNBUFFERED=1 -> send logs straight to stdout (so `docker logs` shows them immediately)
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

# Set the working directory inside the image
WORKDIR /app

# Copy only requirements first to leverage Docker layer caching
COPY app/requirements.txt /app/requirements.txt

# Install dependencies (no cache = smaller image)
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy the rest of the app
COPY app/ /app/

# The container will listen on this port at runtime
EXPOSE 5000

# Start the app (host 0.0.0.0 means "accept traffic from outside the container")
CMD ["python", "app.py"]
