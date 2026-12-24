FROM python:3.12-slim

WORKDIR /app

COPY requirements-portable.txt requirements-dbt-portable.txt ./

RUN python -m venv /opt/pipeline \
    && /opt/pipeline/bin/pip install --no-cache-dir -r requirements-portable.txt \
    && python -m venv /opt/dbt \
    && /opt/dbt/bin/pip install --no-cache-dir -r requirements-dbt-portable.txt

ENV PATH="/opt/pipeline/bin:$PATH"

COPY . .

CMD ["python", "-m", "streamlit", "run", "dashboard.py", "--server.address=0.0.0.0"]
