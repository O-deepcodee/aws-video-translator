import os
import boto3
from error_handlers import handle_errors

s3 = boto3.client('s3', region_name=os.getenv('AWS_REGION'))

@handle_errors
def handler(event, context):
    """
    Generate SRT subtitles from transcript JSON and upload to intermediate S3 bucket.
    """
    transcript = event.get('transcript', {}).get('results', {}).get('items', [])
    video_id = event['video_id']
    bucket = os.getenv('S3_INTERMEDIATE_BUCKET')
    srt_lines = []
    index = 1

    # Build SRT entries
    for item in transcript:
        if item.get('alternatives') and 'start_time' in item:
            start = float(item['start_time'])
            end = float(item.get('end_time', start + 1))
            text = item['alternatives'][0]['content']
            # Format times
            def fmt(t):
                h = int(t // 3600)
                m = int((t % 3600) // 60)
                s = int(t % 60)
                ms = int((t - int(t)) * 1000)
                return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
            srt_lines.append(f"{index}")
            srt_lines.append(f"{fmt(start)} --> {fmt(end)}")
            srt_lines.append(text)
            srt_lines.append("")
            index += 1

    srt_content = '\n'.join(srt_lines)
    key = f"{video_id}/subtitles.srt"
    # Upload SRT file
    s3.put_object(Bucket=bucket, Key=key, Body=srt_content.encode('utf-8'), ContentType='text/plain')
    return {**event, 'subtitles_key': key}
