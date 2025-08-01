# IAM Role for Lambda Functions
resource "aws_iam_role" "lambda" {
  name = "${var.environment}-lambda-role"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume_role.json
  tags = { Environment = var.environment }
}

# Inline policy for Lambda permissions
resource "aws_iam_policy" "lambda_policy" {
  name        = "${var.environment}-lambda-policy"
  description = "Permissions for video translator Lambdas"
  policy      = data.aws_iam_policy_document.lambda_policy.json
}

resource "aws_iam_role_policy_attachment" "lambda_basic" {
  role       = aws_iam_role.lambda.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaVPCAccessExecutionRole"
}

resource "aws_iam_role_policy_attachment" "xray_write" {
  role       = aws_iam_role.lambda.name
  policy_arn = "arn:aws:iam::aws:policy/AWSXRayDaemonWriteAccess"
}

resource "aws_iam_role_policy_attachment" "lambda_custom" {
  role       = aws_iam_role.lambda.name
  policy_arn = aws_iam_policy.lambda_policy.arn
}

# IAM Role for Step Functions
resource "aws_iam_role" "step_functions" {
  name = "${var.environment}-step-functions-role"
  assume_role_policy = data.aws_iam_policy_document.sf_assume_role.json
  tags = { Environment = var.environment }
}

resource "aws_iam_policy" "step_functions_policy" {
  name        = "${var.environment}-step-functions-policy"
  policy      = data.aws_iam_policy_document.sf_policy.json
}

resource "aws_iam_role_policy_attachment" "sf_custom" {
  role       = aws_iam_role.step_functions.name
  policy_arn = aws_iam_policy.step_functions_policy.arn
}

# Policy Documents
data "aws_iam_policy_document" "lambda_assume_role" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

data "aws_iam_policy_document" "lambda_policy" {
  statement {
    effect = "Allow"
    actions = [
      "s3:PutObject",
      "s3:GetObject",
      "s3:ListBucket",
      "rds-db:connect",
      "secretsmanager:GetSecretValue",
      "elasticache:Connect",
      "comprehend:DetectDominantLanguage",
      "transcribe:StartTranscriptionJob",
      "translate:TranslateText",
      "polly:SynthesizeSpeech",
      "logs:CreateLogGroup",
      "logs:CreateLogStream",
      "logs:PutLogEvents",
      "xray:PutTraceSegments",
      "xray:PutTelemetryRecords"
    ]
    resources = ["*"]
  }
}

data "aws_iam_policy_document" "sf_assume_role" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["states.${var.aws_region}.amazonaws.com"]
    }
  }
}

data "aws_iam_policy_document" "sf_policy" {
  statement {
    effect = "Allow"
    actions = [
      "lambda:InvokeFunction",
      "lambda:InvokeAsync",
      "states:StartExecution",
      "sns:Publish",
      "logs:CreateLogGroup",
      "logs:CreateLogStream",
      "logs:PutLogEvents"
    ]
    resources = ["*"]
  }
}
