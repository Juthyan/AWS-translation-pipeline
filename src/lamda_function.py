import json
import boto3
import uuid
import os
import urllib.request
import json


bedrock = boto3.client(
    service_name='bedrock',
    region_name='ca-central-1'
)

bedrock_runtime = boto3.client(
    service_name='bedrock-runtime',
    region_name='ca-central-1'
)

transcribe_client = boto3.client('transcribe')

s3_client = boto3.client('s3')

polly_client = boto3.client(
    'polly',
    region_name='ca-central-1'
)

MODEL_ID = "ca.amazon.nova-lite-v1:0"
BUCKET_NAME = os.environ['BUCKET_NAME']
OUTPUT_PREFIX_TRANSLATION = os.environ['OUTPUT_PREFIX_TRANSLATION']
OUTPUT_PREFIX_AUDIO = os.environ['OUTPUT_PREFIX_AUDIO']


def lambda_handler(event, context):
    if event.get('source') == 'aws.transcribe' and event.get('detail-type') == 'Transcribe Job State Change':
        detail = event.get('detail', {})
        status = detail.get('TranscriptionJobStatus')

        if status == 'COMPLETED':
            job_name = detail.get('TranscriptionJobName')
            transcript_details = transcribe_client.get_transcription_job(TranscriptionJobName=job_name)
            transcript_file_uri = transcript_details['TranscriptionJob']['Transcript']['TranscriptFileUri']

            transcript_response = s3_client.get_object(
                Bucket=BUCKET_NAME,
                Key=f'transcripts/{job_name}.json'
            )

            transcript_data = json.loads(
                transcript_response['Body'].read().decode('utf-8')
            )

            transcript_text = transcript_data['results']['transcripts'][0]['transcript']

            prompt = f"""
            Translate the following transcript into Spanish.

            Preserve the original meaning and structure.
            Return only the translated text.

            Transcript:
            {transcript_text}
            """

            body = {
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "text": prompt
                            }
                        ]
                    }
                ],
                "inferenceConfig": {
                    "maxTokens": 4096,
                    "temperature": 0.2
                }
            }

            response = bedrock_runtime.invoke_model(
                modelId=MODEL_ID,
                body=json.dumps(body),
                contentType="application/json",
                accept="application/json"
            )

            response_body = json.loads(response['body'].read())

            stop_reason = response_body.get('stopReason')

            if stop_reason != 'end_turn':
                raise Exception(
                    f"Translation incomplete or interrupted: {stop_reason}"
                )

            translated_text = response_body[
                'output'
            ]['message']['content'][0]['text']

            s3_client.put_object(
                Bucket=BUCKET_NAME,
                Key=f"{OUTPUT_PREFIX_TRANSLATION}{job_name}.txt",
                Body=translated_text.encode("utf-8"),
                ContentType="text/plain; charset=utf-8"
            )

            print(f"Translation completed: {job_name}")

            polly_response = polly_client.synthesize_speech(
                Text=translated_text,
                OutputFormat='mp3',
                VoiceId='Lucia',
                Engine='standard',
                LanguageCode='es-ES'
            )

            audio_stream = polly_response['AudioStream'].read()

            s3_client.put_object(
                Bucket=BUCKET_NAME,
                Key=f'{OUTPUT_PREFIX_AUDIO}{job_name}.mp3',
                Body=audio_stream,
                ContentType='audio/mpeg'
            )
            
            print(f"Audio generation completed: {job_name}")

            return
        elif status == 'FAILED':
            print("Transcription failed")
            return 

    records = event.get('Records', [])

    if not records:
        print("No S3 records found")
        return
    bucket = records[0]['s3']['bucket']['name']
    key = records[0]['s3']['object']['key']
    s3_uri = f"s3://{bucket}/{key}"
    job_name = f"transcription-{uuid.uuid4()}"
    response = transcribe_client.start_transcription_job(
        TranscriptionJobName=job_name,
        LanguageCode='en-US',
        MediaFormat='mp4',
        Media={
            'MediaFileUri': s3_uri
        },
        OutputBucketName=bucket,
        OutputKey='transcripts/',
    )
    return {
        'statusCode': 200,
        'body': json.dumps({
            'message': 'Transcription started',
            'jobName': job_name
        })
    }
