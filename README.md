\# Serverless Notes API



An authenticated REST API for creating, reading, updating, and deleting personal notes. The API runs on AWS, Terraform manages the infrastructure, and GitHub Actions runs tests and previews infrastructure changes.



\## Architecture



```mermaid

flowchart LR

&#x20;   Client\[API client] -->|Sign in| Cognito\[Amazon Cognito]

&#x20;   Cognito -->|ID token| Client

&#x20;   Client -->|HTTPS request with ID token| API\[Amazon API Gateway]

&#x20;   API -.->|Uses Cognito user pool authorizer| Cognito

&#x20;   API --> Lambda\[AWS Lambda - Python]

&#x20;   Lambda --> DB\[(Amazon DynamoDB)]

&#x20;   Lambda --> Logs\[Amazon CloudWatch Logs]

```



API Gateway requires a valid Cognito ID token on every notes route. Lambda gets the caller's identity from the authenticated request and uses it as the DynamoDB partition key (`user\_id`). Each note has a `note\_id` sort key, so knowing a note ID alone does not grant access to another user's data.



\## API routes



| Method | Route | Purpose |

| --- | --- | --- |

| `POST` | `/notes` | Create a note |

| `GET` | `/notes` | List the caller's notes |

| `GET` | `/notes/{note\_id}` | Get one note |

| `PUT` | `/notes/{note\_id}` | Update one note |

| `DELETE` | `/notes/{note\_id}` | Delete one note |



\## Infrastructure and delivery



\- \*\*Terraform state:\*\* A private, versioned S3 bucket stores remote state and uses native S3 state locking. The backend is bootstrapped separately from the application infrastructure.

\- \*\*Continuous integration:\*\* GitHub Actions runs Python unit tests and Terraform checks without AWS credentials.

\- \*\*Infrastructure preview:\*\* A manually triggered workflow on `main` uses GitHub OIDC to assume a scoped AWS plan role without long-lived AWS access keys. It runs `terraform plan`, not `terraform apply`.

\- \*\*Deployment:\*\* Infrastructure changes are reviewed and applied manually. Consistent Lambda packaging across Windows and Linux prevents package-only plan differences.

\- \*\*Observability:\*\* Lambda writes to Amazon CloudWatch Logs with a seven-day retention period.



\## Verification



\- A request to `/notes` without a token returned `401 Unauthorized`.

\- All five authenticated routes passed live checks. A second user received `404 Not Found` when trying to read a note owned by the first user.

\- The deployed Lambda passed a smoke test by querying DynamoDB for a synthetic user. See the \[Lambda smoke-test runbook](docs/lambda-smoke-test.md).

\- The GitHub Actions Terraform plan reported `No changes` after deployment.

