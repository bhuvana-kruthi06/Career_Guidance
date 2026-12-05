FROM eclipse-temurin:24-jre
ARG INSTALL_SEMANTIC_MATCHER=false
RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 python3-venv curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY backend/target/career-guidance-api-0.1.0.jar /app/app.jar
COPY backend/matcher_cli.py /app/backend/matcher_cli.py
COPY backend/vader_cli.py /app/backend/vader_cli.py
COPY data_processing /app/data_processing
COPY data/resources/skill_resources.json /app/data/resources/skill_resources.json
COPY data/projects/project_catalog.json /app/data/projects/project_catalog.json
COPY backend/requirements-runtime.txt /app/requirements-runtime.txt
COPY backend/requirements-semantic.txt /app/requirements-semantic.txt
RUN python3 -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir -r /app/requirements-runtime.txt \
    && if [ "$INSTALL_SEMANTIC_MATCHER" = "true" ]; then /opt/venv/bin/pip install --no-cache-dir -r /app/requirements-semantic.txt; fi \
    && useradd --system --uid 10001 --create-home appuser \
    && mkdir -p /home/appuser/.cache/huggingface \
    && chown -R appuser:appuser /app /opt/venv /home/appuser/.cache
USER 10001
ENV HF_HOME=/home/appuser/.cache/huggingface
EXPOSE 8091
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
