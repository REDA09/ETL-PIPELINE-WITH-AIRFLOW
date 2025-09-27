# scripts/extract.py
import os
import boto3
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

# Variables MinIO
MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "localhost:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ROOT_USER")
MINIO_SECRET_KEY = os.getenv("MINIO_ROOT_PASSWORD")
MINIO_BUCKET_RAW = os.getenv("MINIO_BUCKET_RAW", "raw-weather")

CSV_FILE = os.getenv("CSV_FILE", "data/weather_maroc.csv")

def extract_to_minio():
    # Lire le CSV local
    df = pd.read_csv(CSV_FILE)
    print(f"Nombre de lignes extraites: {len(df)}")

    # Connexion MinIO
    s3_client = boto3.client(
        's3',
        endpoint_url=f"http://{MINIO_ENDPOINT}",
        aws_access_key_id=MINIO_ACCESS_KEY,
        aws_secret_access_key=MINIO_SECRET_KEY
    )

    # Créer le bucket s'il n'existe pas
    try:
        s3_client.create_bucket(Bucket=MINIO_BUCKET_RAW)
    except s3_client.exceptions.BucketAlreadyOwnedByYou:
        pass

    # Sauvegarde CSV dans MinIO
    s3_client.upload_file(CSV_FILE, MINIO_BUCKET_RAW, "weather_maroc_raw.csv")
    print(f"CSV brut uploadé dans MinIO bucket: {MINIO_BUCKET_RAW}")

if __name__ == "__main__":
    extract_to_minio()
