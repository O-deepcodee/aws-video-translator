import os
import boto3
import time
import json
from error_handlers import handle_errors

transcribe_client = boto3.client('transcribe', region_name=os.getenv('AWS_REGION'))
s3 = boto3.client('s3', region_name=os.getenv('AWS_REGION'))

@handle_errors
def handler(event, context):
    job_name = f"{event['video_id']}-transcribe"
    bucket = os.getenv('S3_INTERMEDIATE_BUCKET')
    audio_key = event['audio_key']
    s3_uri = f"s3://{bucket}/{audio_key}"

    transcribe_client.start_transcription_job(
        TranscriptionJobName=job_name,
        Media={'MediaFileUri': s3_uri},
        MediaFormat='wav',
        LanguageCode=event['source_language'],
        OutputBucketName=bucket
    )
    # Poll until completion
    while True:
        status = transcribe_client.get_transcription_job(TranscriptionJobName=job_name)
        j = status['TranscriptionJob']
        if j['TranscriptionJobStatus'] in ['COMPLETED', 'FAILED']:
            break
        time.sleep(5)
    if j['TranscriptionJobStatus'] != 'COMPLETED':
        raise Exception('TranscriptionFailed')
    # Retrieve transcript JSON
    transcript_key = f"{event['video_id']}/{job_name}.json"
    response = s3.get_object(Bucket=bucket, Key=transcript_key)
    transcript_json = json.loads(response['Body'].read())
    return {**event, 'transcript': transcript_json, 'transcript_key': transcript_key}
