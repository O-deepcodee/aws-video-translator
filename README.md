# AWS Video Translator

**AWS Video Translator** is an end-to-end web application that allows users to upload videos and automatically translates and synthesizes audio into Turkish (or other selected languages). It includes:

- **Flask REST API** with JWT auth, rate limiting, presigned S3 uploads
- **AWS Step Functions** orchestration of Lambda tasks
- **Lambda Functions** for metadata validation, audio extraction, language detection, transcription, translation, SSML building, subtitle generation, speech synthesis, video merging, metadata update, and cleanup
- **Redis** cache for checksum deduplication
- **PostgreSQL** for metadata and glossary storage
- **S3 Buckets** for inputs, intermediate artifacts, and outputs (with lifecycle rules)
- **CloudWatch & X-Ray** for monitoring, logging, and alarms
- **Next.js Frontend** for job submission, status polling, download
- **GitHub Actions** CI/CD for linting, tests, Terraform, Docker builds, and deployments

## Project Structure

```
proje/
├── infra/                # Terraform modules and configs
├── backend/              # Flask API
├── tasks/                # Lambda function code
├── frontend/             # Next.js user dashboard
├── admin/                # React admin panel (glossary management)
└── .github/workflows/    # CI/CD pipelines
```

## Prerequisites

- AWS Account with permissions for VPC, IAM, Lambda, Step Functions, RDS, ElastiCache, S3, CloudWatch, SNS
- Terraform 1.3+
- Docker & AWS CLI configured
- Node.js 18+, npm
- Python 3.10+

## Setup

### 1. Terraform Infrastructure

1. Configure `infra/terraform.tfvars`:
   ```hcl
   aws_region     = "us-east-1"
   environment    = "dev"
   public_subnets = ["10.0.1.0/24", "10.0.2.0/24"]
   private_subnets= ["10.0.10.0/24", "10.0.11.0/24"]
   db_name        = "videos"
   db_username    = "admin"
   db_password    = "SuperSecret123"
   bucket_prefix  = "myapp"
   alarm_email    = "ops@example.com"
   lambda_functions = ["ValidateMetadata","ExtractAudio","DetectLanguage",...]
   sns_topic_name = "dev-alerts"
   alarm_email    = "alerts@example.com"
   step_function_arn = ""  # will be set after apply
   ```
2. Initialize & apply:
   ```bash
   cd infra
   terraform init
   terraform apply
   ```

### 2. Backend API

1. Copy `.env.example` to `.env` in `backend/` and fill:
   ```ini
   SECRET_KEY=
   JWT_SECRET_KEY=
   DATABASE_URL=postgres://admin:SuperSecret123@<RDS_ENDPOINT>:5432/videos
   AWS_REGION=us-east-1
   S3_INPUT_BUCKET=myapp-inputs
   S3_INTERMEDIATE_BUCKET=myapp-intermediate
   S3_OUTPUT_BUCKET=myapp-outputs
   STATE_MACHINE_ARN=arn:aws:states:...:dev-video-translator
   REDIS_HOST=<ElasticacheEndpoint>
   REDIS_PORT=6379
   REDIS_PASSWORD=
   VIRUSTOTAL_API_KEY=
   AZURE_TRANSLATOR_ENDPOINT=
   AZURE_TRANSLATOR_KEY=
   AZURE_TRANSLATOR_REGION=
   POLLY_VOICE_ID=Burcu
   SNS_TOPIC_ARN=arn:aws:sns:...:dev-alerts
   ```
2. Build & run locally:
   ```bash
   cd backend
   pip install -r requirements.txt
   flask db upgrade
   flask run
   ```

### 3. Frontend

1. Copy `.env.local.example` to `.env.local` in `frontend/`:
   ```env
   NEXT_PUBLIC_API_URL=http://localhost:5000
   ```
2. Install & start:
   ```bash
   cd frontend
   npm ci
   npm run dev
   ```

### 4. Admin Panel

```bash
cd admin
npm ci
npm start
```

### 5. CI/CD

- **GitHub Actions**: on push to `main`, runs lint, tests, Terraform plan, builds Docker & Next.js, deploys to ECR/ECS and S3/CloudFront.

## Monitoring & Dashboards

- CloudWatch Metrics & Alarms for Lambda errors/durations and Step Functions failures
- X-Ray tracing enabled in all Lambda and API
- Grafana integration available (provision dashboards separately)

## Cleanup

To tear down infra:
```bash
cd infra
terraform destroy
```

---

For detailed component docs and troubleshooting, see subfolders' READMEs.
