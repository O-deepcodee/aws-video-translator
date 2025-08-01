import os
import boto3
import requests
import psycopg2
from error_handlers import handle_errors
from redis_cache import get_checksum, set_checksum

s3 = boto3.client('s3', region_name=os.getenv('AWS_REGION'))

VT_API_KEY = os.getenv('VIRUSTOTAL_API_KEY')
DB_HOST = os.getenv('DB_HOST')
DB_PORT = os.getenv('DB_PORT', '5432')
DB_NAME = os.getenv('DB_NAME')
DB_USER = os.getenv('DB_USER')
DB_PASSWORD = os.getenv('DB_PASSWORD')

@handle_errors
def handler(event, context):
    """Validate metadata, scan file, and insert initial record into RDS."""
    video_id = event.get('video_id')
    input_key = event.get('input_key')
    bucket = os.getenv('S3_INPUT_BUCKET')

    # Compute checksum and cache
    head = s3.head_object(Bucket=bucket, Key=input_key)
    checksum = head.get('ETag', '').strip('"')
    cached = get_checksum(input_key)
    if cached and cached == checksum:
        # Already processed
        return {**event, 'status': 'SKIPPED'}
    set_checksum(input_key, checksum)

    # VirusTotal scan
    vt_resp = requests.get(
        f"https://www.virustotal.com/api/v3/files/{checksum}",
        headers={"x-apikey": VT_API_KEY}
    )
    if vt_resp.status_code != 200 or vt_resp.json().get('data', {}).get('attributes', {}).get('last_analysis_stats', {}).get('malicious', 0) > 0:
        raise Exception('VirusDetected')

    # Insert into PostgreSQL
    conn = psycopg2.connect(host=DB_HOST, port=DB_PORT, dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO videos (id, input_key, status, target_language) VALUES (%s, %s, %s, %s)",
        (video_id, input_key, 'VALIDATED', event.get('target_language'))
    )
    conn.commit()
    cur.close()
    conn.close()

    return {**event, 'status': 'VALIDATED'}
