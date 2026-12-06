locals {
  notes_function_name = local.resource_basename
}

data "archive_file" "notes" {
  type                    = "zip"
  source_content          = replace(file("${path.module}/../src/handlers/notes.py"), "\r\n", "\n")
  source_content_filename = "notes.py"
  output_path             = "${path.module}/notes-lambda.zip"
  output_file_mode        = "0644"
}

resource "aws_cloudwatch_log_group" "notes" {
  name              = "/aws/lambda/${local.notes_function_name}"
  retention_in_days = 7
}

resource "aws_iam_role" "notes_lambda" {
  name = "${local.resource_basename}-lambda"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sts:AssumeRole"
      Principal = { Service = "lambda.amazonaws.com" }
    }]
  })
}

resource "aws_iam_role_policy" "notes_lambda" {
  name = "notes-table-and-logs"
  role = aws_iam_role.notes_lambda.name

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "dynamodb:Query",
          "dynamodb:GetItem",
          "dynamodb:PutItem",
          "dynamodb:UpdateItem",
          "dynamodb:DeleteItem"
        ]
        Resource = aws_dynamodb_table.notes.arn
      },
      {
        Effect   = "Allow"
        Action   = ["logs:CreateLogStream", "logs:PutLogEvents"]
        Resource = "${aws_cloudwatch_log_group.notes.arn}:log-stream:*"
      }
    ]
  })
}

resource "aws_lambda_function" "notes" {
  function_name    = local.notes_function_name
  role             = aws_iam_role.notes_lambda.arn
  handler          = "notes.lambda_handler"
  runtime          = "python3.12"
  filename         = data.archive_file.notes.output_path
  source_code_hash = data.archive_file.notes.output_base64sha256
  timeout          = 10

  environment {
    variables = {
      NOTES_TABLE_NAME = aws_dynamodb_table.notes.name
    }
  }

  depends_on = [aws_iam_role_policy.notes_lambda]
}
