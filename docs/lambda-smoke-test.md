# Lambda smoke test

Run from the repository root using PowerShell and AWS CLI credentials for the
account where the notes function is deployed. The caller needs permission to
invoke the function.

```powershell
.\scripts\smoke-lambda.ps1
```

A passing test means the deployed handler can query DynamoDB for a synthetic
user and return an empty notes list. The test does not create or modify notes.
It invokes Lambda directly, so it does not verify API Gateway, Cognito, or
cross-user isolation end to end.
