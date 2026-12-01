terraform {
  backend "s3" {
    region       = "ca-central-1"
    key          = "serverless-notes-api/terraform.tfstate"
    encrypt      = true
    use_lockfile = true
  }
}
