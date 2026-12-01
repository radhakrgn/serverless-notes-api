\# Serverless Notes API



A production-style serverless REST API on AWS for creating and managing personal notes, fully provisioned with \*\*Terraform\*\* and deployed via \*\*GitHub Actions\*\*.



> Status: 🚧 In progress — target completion Dec 16, 2026



\## Architecture



```mermaid

flowchart LR

&#x20;   U\[Client / curl / Postman] -->|1. Sign in| C\[Amazon Cognito<br/>User Pool]

&#x20;   C -->|2. JWT token| U

&#x20;   U -->|3. HTTPS + JWT| A\[API Gateway<br/>REST API]

&#x20;   A -->|4. Validate token| C

&#x20;   A -->|5. Invoke| L\[AWS Lambda<br/>Python 3.12]

&#x20;   L -->|6. CRUD| D\[(DynamoDB<br/>notes table)]

&#x20;   L -.->|Logs \& metrics| W\[CloudWatch]

&#x20;   A -.->|Access logs| W



&#x20;   subgraph CI/CD

&#x20;     G\[GitHub repo] -->|push to main| GA\[GitHub Actions]

&#x20;     GA -->|terraform plan / apply| TF\[Terraform]

&#x20;   end

&#x20;   TF -.->|provisions| A \& L \& D \& C

```



\## Tech Stack



| Layer | Service | Purpose |

|---|---|---|

| Auth | Amazon Cognito | User sign-up/sign-in, JWT issuance |

| API | Amazon API Gateway | REST endpoints, Cognito authorizer |

| Compute | AWS Lambda (Python) | Business logic for notes CRUD |

| Data | Amazon DynamoDB | Serverless NoSQL storage, on-demand billing |

| Observability | Amazon CloudWatch | Logs, metrics, alarms |

| IaC | Terraform | All infrastructure as code, remote state in S3 |

| CI/CD | GitHub Actions | Lint, test, plan, and apply on push |



\## API Endpoints (planned)



| Method | Path | Description |

|---|---|---|

| POST | `/notes` | Create a note |

| GET | `/notes` | List the caller's notes |

| GET | `/notes/{id}` | Get one note |

| PUT | `/notes/{id}` | Update a note |

| DELETE | `/notes/{id}` | Delete a note |



All endpoints require a valid Cognito JWT in the `Authorization` header.



\## Repository Layout



