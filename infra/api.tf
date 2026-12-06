locals {
  notes_stage = local.environment
  notes_routes = {
    list   = { method = "GET", item = false }
    create = { method = "POST", item = false }
    read   = { method = "GET", item = true }
    update = { method = "PUT", item = true }
    delete = { method = "DELETE", item = true }
  }
}

resource "aws_cognito_user_pool" "notes" {
  name = "${local.resource_basename}-users"

  admin_create_user_config {
    allow_admin_create_user_only = true
  }
}

resource "aws_cognito_user_pool_client" "notes" {
  name                          = "${local.resource_basename}-cli"
  user_pool_id                  = aws_cognito_user_pool.notes.id
  generate_secret               = false
  explicit_auth_flows           = ["ALLOW_ADMIN_USER_PASSWORD_AUTH"]
  prevent_user_existence_errors = "ENABLED"
}

resource "aws_api_gateway_rest_api" "notes" {
  name = local.resource_basename

  endpoint_configuration {
    types = ["REGIONAL"]
  }
}

resource "aws_api_gateway_authorizer" "notes" {
  name                           = "notes-cognito"
  rest_api_id                    = aws_api_gateway_rest_api.notes.id
  type                           = "COGNITO_USER_POOLS"
  identity_source                = "method.request.header.Authorization"
  identity_validation_expression = "^${aws_cognito_user_pool_client.notes.id}$"
  provider_arns                  = [aws_cognito_user_pool.notes.arn]
}

resource "aws_api_gateway_resource" "notes" {
  rest_api_id = aws_api_gateway_rest_api.notes.id
  parent_id   = aws_api_gateway_rest_api.notes.root_resource_id
  path_part   = "notes"
}

resource "aws_api_gateway_resource" "note" {
  rest_api_id = aws_api_gateway_rest_api.notes.id
  parent_id   = aws_api_gateway_resource.notes.id
  path_part   = "{id}"
}

resource "aws_api_gateway_method" "notes" {
  for_each = local.notes_routes

  rest_api_id   = aws_api_gateway_rest_api.notes.id
  resource_id   = each.value.item ? aws_api_gateway_resource.note.id : aws_api_gateway_resource.notes.id
  http_method   = each.value.method
  authorization = "COGNITO_USER_POOLS"
  authorizer_id = aws_api_gateway_authorizer.notes.id
}

resource "aws_api_gateway_integration" "notes" {
  for_each = aws_api_gateway_method.notes

  rest_api_id             = each.value.rest_api_id
  resource_id             = each.value.resource_id
  http_method             = each.value.http_method
  integration_http_method = "POST"
  type                    = "AWS_PROXY"
  uri                     = aws_lambda_function.notes.invoke_arn
}

resource "aws_lambda_permission" "notes_api" {
  for_each = toset(["notes", "notes/*"])

  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.notes.function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_api_gateway_rest_api.notes.execution_arn}/${local.notes_stage}/*/${each.key}"
}

resource "aws_api_gateway_deployment" "notes" {
  rest_api_id = aws_api_gateway_rest_api.notes.id

  # Hash the API configuration, not provider-computed resource metadata.
  triggers = {
    redeployment = sha256(replace(file("${path.module}/api.tf"), "\r\n", "\n"))
  }

  depends_on = [
    aws_api_gateway_authorizer.notes,
    aws_api_gateway_method.notes,
    aws_api_gateway_integration.notes,
  ]

  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_api_gateway_stage" "notes" {
  rest_api_id   = aws_api_gateway_rest_api.notes.id
  deployment_id = aws_api_gateway_deployment.notes.id
  stage_name    = local.notes_stage

  depends_on = [aws_lambda_permission.notes_api]
}

output "notes_api_url" {
  description = "Base URL of the authenticated notes REST API."
  value       = aws_api_gateway_stage.notes.invoke_url
}
