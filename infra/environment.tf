locals {
  # Keep the existing default workspace's resource names and state unchanged.
  environment       = terraform.workspace == "default" ? "dev" : terraform.workspace
  resource_basename = terraform.workspace == "default" ? "serverless-notes-api" : "serverless-notes-api-${local.environment}"
}
