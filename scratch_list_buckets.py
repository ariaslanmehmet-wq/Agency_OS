import google.auth
from google.cloud import storage

def list_buckets():
    try:
        credentials, project = google.auth.default()
        print(f"Project ID: {project}")
        storage_client = storage.Client(credentials=credentials, project=project)
        buckets = list(storage_client.list_buckets())
        print("Buckets:")
        for bucket in buckets:
            print(f"- {bucket.name}")
            print(f"  Files in {bucket.name}:")
            blobs = storage_client.list_blobs(bucket.name)
            for blob in blobs:
                print(f"    - {blob.name}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    list_buckets()
