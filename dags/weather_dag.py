from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import os

# Ajouter le chemin des scripts
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from extract import extract_to_minio
from transform import transform_minio_csv
from load import load_to_postgres

# Arguments par défaut du DAG
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}

# Définir le DAG
with DAG(
    'weather_etl_dag',
    default_args=default_args,
    description='Pipeline ETL météo Maroc',
    schedule_interval='@daily',  # Exécution quotidienne
    start_date=datetime(2025, 1, 1),
    catchup=False,
    max_active_runs=1,
) as dag:

    # Tâche 1 : Extract
    extract_task = PythonOperator(
        task_id='extract_upload_minio',
        python_callable=extract_to_minio
    )

    # Tâche 2 : Transform
    transform_task = PythonOperator(
        task_id='transform_csv',
        python_callable=transform_minio_csv
    )

    # Tâche 3 : Load
    load_task = PythonOperator(
        task_id='load_postgres',
        python_callable=load_to_postgres
    )

    # Définir l’ordre d’exécution
    extract_task >> transform_task >> load_task
