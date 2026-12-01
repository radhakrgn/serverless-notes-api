# Serverless Notes API

A serverless REST API for creating and managing personal notes on AWS. This project is in development. The planned design uses Terraform for infrastructure and GitHub Actions for CI/CD.

## Planned architecture

```mermaid
flowchart TD
    U[Client] -->|Sign in| C[Amazon Cognito]
    U -->|HTTPS request with JWT| A[Amazon API Gateway REST API]
    C -.->|User pool for authorizer| A
    A -->|Invoke| L[AWS Lambda]
    L -->|Read and write notes| D[(Amazon DynamoDB)]
    A -.->|Access logs| W[Amazon CloudWatch]
    L -.->|Function logs| W
    G[GitHub Actions] -->|Plan and apply| T[Terraform]
```

Amazon Cognito issues the token the client sends to API Gateway. The planned API uses that identity to keep each user's notes separate.

## Planned endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/notes` | Create a note |
| GET | `/notes` | List the caller's notes |
| GET | `/notes/{id}` | Get a note |
| PUT | `/notes/{id}` | Update a note |
| DELETE | `/notes/{id}` | Delete a note |

## Repository layout

- `infra/`: Terraform configuration
- `src/handlers/`: Lambda handler code
- `docs/`: Supporting documentation
- `.github/workflows/`: GitHub Actions workflows
