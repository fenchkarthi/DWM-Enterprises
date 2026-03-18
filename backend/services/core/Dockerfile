FROM python:3.11-slim

WORKDIR /app

# Install shared library
COPY shared/ /shared/
RUN pip install -e /shared/

WORKDIR /app/service
COPY services/core/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY services/core/ .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
