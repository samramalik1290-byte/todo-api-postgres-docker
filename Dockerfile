# Small, official Python base image
FROM python:3.11-slim

# Working directory inside the container
WORKDIR /app

# Install dependencies first (separate layer) so Docker can cache this
# step and skip reinstalling packages every time only main.py changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the project (main.py, etc.)
COPY . .

# The port uvicorn will listen on inside the container
EXPOSE 8000

# Start the API. --host 0.0.0.0 is required so the server accepts
# connections from outside the container (not just from localhost
# inside it).
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
