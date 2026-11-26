FROM python:3.11-slim

WORKDIR /app

COPY main.py test_main.py ./

ENV PYTHONUNBUFFERED=1

CMD ["python", "main.py"]
