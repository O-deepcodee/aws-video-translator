import os
import boto3
from error_handlers import handle_errors

sfn = boto3.client('stepfunctions', region_name=os.getenv('AWS_REGION'))
s3 = boto3.client('s3', region_name=os.getenv('AWS_REGION'))

@handle_errors
def handler(event, context):
    # Send notification via SNS or WebSocket
    # For simplicity, publish to SNS topic
    sns = boto3.client('sns', region_name=os.getenv('AWS_REGION'))
    topic_arn = os.getenv('SNS_TOPIC_ARN')
    message = {'video_id': event.get('video_id'), 'status': event.get('status'), 'error': event.get('ErrorInfo')}
    sns.publish(TopicArn=topic_arn, Message=str(message))

    # Cleanup intermediate files in S3
    bucket = os.getenv('S3_INTERMEDIATE_BUCKET')
    keys_to_delete = []
    for k in ['audio_key','transcript_key','subtitles_key','speech_key']:
        if event.get(k):
            keys_to_delete.append({'Key': event[k]})
    if keys_to_delete:
        s3.delete_objects(Bucket=bucket, Delete={'Objects': keys_to_delete})

    return event
