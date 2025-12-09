# Custom Airflow Docker image with additional dependencies
FROM apache/airflow:2.9.2-python3.12

# Install additional Python packages
COPY requirements-docker.txt /requirements.txt
RUN pip install --no-cache-dir -r /requirements.txt

# # copy dbt project (logs/, target/, dbt_packages/ excluded via .dockerignore)
# COPY dbt_project /opt/airflow/dbt_project

# Set ownership for airflow user
# RUN chown -R airflow:0 /opt/airflow/dbt_project

USER airflow

