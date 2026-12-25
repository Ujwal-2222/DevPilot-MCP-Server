FROM python:3.14-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements-docker.txt .

RUN python -m pip install --no-cache-dir -r requirements-docker.txt

RUN useradd --create-home devpilot

COPY --chown=devpilot:devpilot app/ ./app/

USER devpilot

CMD ["python", "-m", "app.server"]
