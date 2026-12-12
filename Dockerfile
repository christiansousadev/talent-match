FROM python:3.12-slim-trixie
WORKDIR /srv
ENV PYTHONUNBUFFERED=1 STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
COPY requirements*.txt .
RUN pip install --no-cache-dir -r requirements.txt
ARG SEMANTICO=0
RUN if [ "$SEMANTICO" = 1 ]; then pip install --index-url https://download.pytorch.org/whl/cpu torch && pip install -r requirements-ia.txt; fi
COPY . .
