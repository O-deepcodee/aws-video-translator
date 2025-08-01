import os
import subprocess
import boto3
from error_handlers import handle_errors

s3 = boto3.client('s3', region_name=os.getenv('AWS_REGION'))

@handle_errors
def handler(event, context):
    bucket = os.getenv('S3_INPUT_BUCKET')
    intermediate_bucket = os.getenv('S3_INTERMEDIATE_BUCKET')
    input_key = event['input_key']
    video_id = event['video_id']

    # Download video to temp
    local_video = f"/tmp/{video_id}.mp4"
    s3.download_file(bucket, input_key, local_video)

    # Extract audio to wav
    local_audio = f"/tmp/{video_id}.wav"
    cmd = ["ffmpeg", "-i", local_video, "-vn", "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1", local_audio]
    subprocess.check_call(cmd)

    # Upload audio
    audio_key = f"{video_id}/audio.wav"
    s3.upload_file(local_audio, intermediate_bucket, audio_key)

    return {**event, 'audio_key': audio_key}
