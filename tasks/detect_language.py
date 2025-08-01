import os
import boto3
import time
from error_handlers import handle_errors

transcribe_client = boto3.client('transcribe', region_name=os.getenv('AWS_REGION'))

@handle_errors
def handler(event, context):
    video_id = event['video_id']
    audio_key = event['audio_key']
    bucket = os.getenv('S3_INTERMEDIATE_BUCKET')
    job_name = f"{video_id}-lang-detect"
    s3_uri = f"s3://{bucket}/{audio_key}"

    transcribe_client.start_transcription_job(
        TranscriptionJobName=job_name,
        Media={'MediaFileUri': s3_uri},
        MediaFormat='wav',
        IdentifyLanguage=True
    )
    # Poll until job completes
    while True:
        status = transcribe_client.get_transcription_job(TranscriptionJobName=job_name)
        job = status['TranscriptionJob']
        if job['TranscriptionJobStatus'] in ['COMPLETED', 'FAILED']:
            break
        time.sleep(5)
    if job['TranscriptionJobStatus'] != 'COMPLETED':
        raise Exception('DetectLanguageFailed')
    # Extract detected language
    langs = job.get('IdentifyLanguageResult', {}).get('LanguageCodes', []) or job.get('IdentifyLanguageResult', {}).get('Languages', [])
    source_lang = langs[0]['LanguageCode'] if langs else None
    return {**event, 'source_language': source_lang}
