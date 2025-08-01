import os
import subprocess
import boto3
from error_handlers import handle_errors

s3 = boto3.client('s3', region_name=os.getenv('AWS_REGION'))

@handle_errors
def handler(event, context):
    video_id = event['video_id']
    input_bucket = os.getenv('S3_INPUT_BUCKET')
    intermediate_bucket = os.getenv('S3_INTERMEDIATE_BUCKET')
    output_bucket = os.getenv('S3_OUTPUT_BUCKET')

    # Local paths
    local_video = f"/tmp/{video_id}.mp4"
    local_speech = f"/tmp/{video_id}.mp3"
    local_subs = f"/tmp/{video_id}.srt"
    local_output = f"/tmp/{video_id}-output.mp4"

    # Download source video, speech, subtitles
    s3.download_file(input_bucket, event['input_key'], local_video)
    s3.download_file(intermediate_bucket, event['speech_key'], local_speech)
    s3.download_file(intermediate_bucket, event['subtitles_key'], local_subs)

    # Merge video, replace audio, add subtitles
    cmd = [
        "ffmpeg", "-i", local_video,
        "-i", local_speech,
        "-vf", f"subtitles={local_subs}",
        "-c:v", "libx264",
        "-c:a", "aac",
        "-b:a", "192k",
        "-y", local_output
    ]
    subprocess.check_call(cmd)

    # Upload final video
    output_key = f"{video_id}/output.mp4"
    s3.upload_file(local_output, output_bucket, output_key)

    return {**event, 'output_key': output_key}
