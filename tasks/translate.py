import os
import boto3
import requests
from error_handlers import handle_errors

translate_client = boto3.client('translate', region_name=os.getenv('AWS_REGION'))
AZURE_ENDPOINT = os.getenv('AZURE_TRANSLATOR_ENDPOINT')
AZURE_KEY = os.getenv('AZURE_TRANSLATOR_KEY')

@handle_errors
def handler(event, context):
    text = event.get('transcript', {}).get('results', {}).get('transcripts', [{}])[0].get('transcript', '')
    source = event.get('source_language')
    target = event.get('target_language')
    aws_response = None
    try:
        aws_response = translate_client.translate_text(
            Text=text,
            SourceLanguageCode=source,
            TargetLanguageCode=target
        )
        translated = aws_response.get('TranslatedText')
    except Exception:
        # Fallback to Azure
        headers = {
            'Ocp-Apim-Subscription-Key': AZURE_KEY,
            'Ocp-Apim-Subscription-Region': os.getenv('AZURE_TRANSLATOR_REGION') or os.getenv('AWS_REGION'),
            'Content-Type': 'application/json'
        }
        body = [{'text': text}]
        url = f"{AZURE_ENDPOINT}/translate?api-version=3.0&from={source}&to={target}"
        resp = requests.post(url, headers=headers, json=body)
        resp.raise_for_status()
        data = resp.json()
        translated = data[0]['translations'][0]['text']
    return {**event, 'translated_text': translated}
