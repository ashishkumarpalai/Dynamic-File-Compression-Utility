
"""Optional cloud transfer helpers. Credentials are supplied by the SDK environment."""
def upload_to_s3(local_path, bucket, key):
    try:
        import boto3
    except ImportError as exc:
        raise RuntimeError("Install boto3 to use S3 support.") from exc
    boto3.client("s3").upload_file(local_path, bucket, key)
    return f"s3://{bucket}/{key}"

def download_from_s3(bucket, key, local_path):
    try:
        import boto3
    except ImportError as exc:
        raise RuntimeError("Install boto3 to use S3 support.") from exc
    boto3.client("s3").download_file(bucket, key, local_path)
    return local_path

def upload_to_gcs(local_path, bucket, blob_name):
    try:
        from google.cloud import storage
    except ImportError as exc:
        raise RuntimeError("Install google-cloud-storage to use GCS support.") from exc
    client = storage.Client()
    blob = client.bucket(bucket).blob(blob_name)
    blob.upload_from_filename(local_path)
    return f"gs://{bucket}/{blob_name}"

def download_from_gcs(bucket, blob_name, local_path):
    try:
        from google.cloud import storage
    except ImportError as exc:
        raise RuntimeError("Install google-cloud-storage to use GCS support.") from exc
    client = storage.Client()
    client.bucket(bucket).blob(blob_name).download_to_filename(local_path)
    return local_path
