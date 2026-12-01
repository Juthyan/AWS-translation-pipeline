# AI-Powered Video Translation Pipeline

An end-to-end serverless pipeline built on AWS to automatically transcribe, translate, and generate audio from video content.

## Overview

This project implements an event-driven media processing pipeline that transforms video content into translated audio.

By combining AWS managed services with generative AI, the application automates the following workflow:

- Extract spoken content from uploaded videos.
- Transcribe speech into text.
- Translate the transcription using a foundation model.
- Generate synthesized speech from the translated text.
- Store the resulting audio file in Amazon S3.

The project explores the integration of traditional cloud services and generative AI within an asynchronous serverless architecture.

## Architecture

### Processing Workflow

1. **Video Upload** – An MP4 video file is uploaded to the `input/` prefix of an Amazon S3 bucket.
2. **Event Notification** – An S3 event triggers an AWS Lambda function.
3. **Transcription** – Amazon Transcribe processes the video and extracts its spoken content.
4. **Transcript Storage** – The transcription result is stored in Amazon S3.
5. **Translation** – Amazon Bedrock translates the extracted text using a foundation model.
6. **Speech Synthesis** – Amazon Polly converts the translated text into speech.
7. **Audio Output** – The generated MP3 file is stored in Amazon S3.

## AWS Services

| Service | Responsibility |
|---|---|
| Amazon S3 | Stores source videos, transcripts and generated audio |
| AWS Lambda | Coordinates processing operations |
| Amazon Transcribe | Converts speech into text |
| Amazon Bedrock | Performs AI-powered translation |
| Amazon Polly | Generates synthesized speech |
| AWS IAM | Manages service permissions and access |

## Technologies

- Python
- Boto3
- AWS Lambda
- Amazon S3
- Amazon Transcribe
- Amazon Bedrock
- Amazon Polly
- AWS IAM

## Engineering Concepts

- Event-driven architecture
- Serverless computing
- Asynchronous processing
- Cloud service orchestration
- Generative AI integration
- Text-to-speech synthesis
- IAM roles and permissions management
- Object storage and event notifications

## Project Objectives

The main objectives were to gain practical experience in:

- Designing and implementing an end-to-end AWS serverless architecture.
- Integrating AI services into an automated backend workflow.
- Managing asynchronous operations across multiple AWS services.
- Understanding IAM policies and service-to-service permissions.
- Combining speech recognition, generative AI and speech synthesis.

## Project Status

**Completed** — Successfully generated an MP3 audio file from translated video content using Amazon Polly.

## Cost Optimization & Architectural Decisions

The architecture was designed with cost efficiency and simplicity in mind.

Rather than introducing additional infrastructure components, the initial implementation relies on AWS managed and serverless services.

### Key Design Decisions

| Decision | Rationale |
|---|---|
| AWS Lambda | Avoids maintaining continuously running compute resources |
| Amazon S3 | Pay-as-you-go object storage |
| Amazon EventBridge | Enables asynchronous workflow progression without continuous polling |
| Amazon Bedrock Nova Lite | Uses a lightweight foundation model for translation |
| No Amazon SQS in the MVP | Additional messaging infrastructure was not justified by the current workload |
| No Amazon DynamoDB in the MVP | Workflow state persistence did not require a dedicated database at this stage |

### Main Cost Drivers

The main variable costs are associated with:

- **Amazon Transcribe:** Audio processing duration.
- **Amazon Bedrock:** Input and output token consumption.
- **Amazon Polly:** Text-to-speech character consumption.
- **Amazon S3:** Storage and API requests.
- **AWS Lambda:** Invocation count and execution duration.
- **Amazon CloudWatch:** Log ingestion and retention.

## Trade-offs & Limitations

### Architectural Trade-offs

The project deliberately prioritizes simplicity and cost efficiency over additional infrastructure complexity.

**1. Serverless execution**

AWS Lambda was selected to avoid maintaining continuously running compute resources. This works well for an event-driven workload where processing starts only when new content is uploaded or becomes available.

**2. Event-driven processing instead of polling**

Amazon EventBridge is used to react to transcription job completion events rather than continuously querying Amazon Transcribe.

This reduces unnecessary requests and avoids keeping execution resources occupied while waiting for asynchronous operations.

**3. No dedicated message queue in the initial implementation**

Amazon SQS was not introduced in the MVP. The current workflow relies on service events and Lambda invocations.

A dedicated queue could become useful if processing volume increases or if more advanced buffering and retry mechanisms are required.

**4. No dedicated workflow database**

The initial implementation does not introduce DynamoDB or another database solely to track workflow state.

This keeps the infrastructure smaller, but limits the ability to query processing history and manage complex workflow states.

### Current Limitations

- No centralized workflow state management.
- No dedicated dead-letter queue for failed processing events.
- No advanced retry and recovery strategy across the entire pipeline.
- No automated cost-per-video reporting.
- No production-grade monitoring and alerting strategy.

### Potential Improvements

As the workload evolves, the architecture could be extended with:

- Amazon SQS for buffering and decoupling processing stages.
- Dead-letter queues for failed events.
- Idempotency mechanisms to prevent duplicate processing.
- DynamoDB for workflow state persistence.
- AWS CloudWatch dashboards and alarms.
- AWS Cost Explorer and usage metrics for cost monitoring.


flowchart TD
    A["🎬 Video Upload<br/>MP4 only · input/ prefix"]

    B["Amazon S3<br/>Input Bucket"]

    C["AWS Lambda<br/>S3TriggerSubtitle"]

    D["Amazon Transcribe<br/>Speech-to-Text"]

    E["Amazon S3<br/>Transcript JSON"]

    F["Amazon EventBridge<br/>Transcription Completed"]

    G["AWS Lambda<br/>Translation Processing"]

    H["Amazon Bedrock<br/>Nova Lite"]

    I["Amazon Polly<br/>Text-to-Speech"]

    J["Amazon S3<br/>Generated MP3"]

    A --> B
    B -->|"ObjectCreated<br/>input/ + .mp4"| C
    C -->|"Start transcription job"| D
    D -->|"Store transcript"| E
    D -.->|"Job completion event"| F
    F -->|"Trigger"| G
    E -->|"Retrieve transcript"| G
    G -->|"Translate text"| H
    H -->|"Translated text"| G
    G -->|"Generate speech"| I
    I -->|"MP3 output"| J

    classDef storage fill:#E8F1FC,stroke:#3973B9,color:#17365D
    classDef compute fill:#FFF1D6,stroke:#D99A27,color:#65430A
    classDef ai fill:#EDE5FA,stroke:#8757B5,color:#45236B
    classDef event fill:#E0F2E9,stroke:#36865B,color:#174D32

    class B,E,J storage
    class C,G compute
    class D,H,I ai
    class F event