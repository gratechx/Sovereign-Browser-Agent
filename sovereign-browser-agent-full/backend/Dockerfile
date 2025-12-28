
# Playwright base image with browsers
FROM mcr.microsoft.com/playwright/python:v1.45.0-focal
WORKDIR /app
COPY backend/ /app/backend/
RUN pip install -r /app/backend/requirements.txt &&     playwright install --with-deps
ENV HEADLESS=true
ENV FRONTEND_ORIGIN="*"
ENV PYTHONPATH=/app
EXPOSE 8080
CMD ["uvicorn", "backend.app:app", "--host", "0.0.0.0", "--port", "8080"]
