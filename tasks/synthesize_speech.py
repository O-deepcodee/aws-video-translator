import os
import boto3
from error_handlers import handle_errors

polly = boto3.client('polly', region_name=os.getenv('AWS_REGION'))
s3 = boto3.client('s3', region_name=os.getenv('AWS_REGION'))

@handle_errors
def handler(event, context):
    video_id = event['video_id']
    ssml = event.get('ssml')
    intermediate_bucket = os.getenv('S3_INTERMEDIATE_BUCKET')

    # Attempt neural voice, fallback to standard
    voice_id = os.getenv('POLLY_VOICE_ID', 'Joanna')
    try:
        resp = polly.synthesize_speech(
            TextType='ssml',
            Text=ssml,
            VoiceId=voice_id,
            Engine='neural',
            OutputFormat='mp3'
        )
    except polly.exceptions.EngineNotSupportedException:
        resp = polly.synthesize_speech(
            TextType='ssml',
            Text=ssml,
            VoiceId=voice_id,
            Engine='standard',
            OutputFormat='mp3'
        )

    audio_key = f"{video_id}/speech.mp3"
    # Upload audio stream
    body = resp['AudioStream'].read()
    s3.put_object(Bucket=intermediate_bucket, Key=audio_key, Body=body, ContentType='audio/mpeg')

    return {**event, 'speech_key': audio_key}
