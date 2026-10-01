FROM apache/airflow:2.10.5-python3.11

# Project dependencies + dbt. The repository itself is mounted at /opt/project.
COPY --chown=airflow:root pyproject.toml README.md /tmp/project/
COPY --chown=airflow:root src /tmp/project/src
RUN pip install --no-cache-dir "/tmp/project[data,dbt]"
