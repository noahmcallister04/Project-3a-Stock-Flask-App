FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY app.py .
COPY model.py .
COPY config.py .
COPY stocks.csv .

# Copy templates directory
COPY templates/ templates/

# Expose port 5000
EXPOSE 5000

ENV FLASK_APP=app.py

CMD ["python", "app.py"]

