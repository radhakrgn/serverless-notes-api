Set-Location "$HOME\\Projects\\serverless-notes-api"



@'

\# Serverless Notes API



A serverless REST API for creating and managing personal notes on AWS. The infrastructure will be managed with Terraform and deployed through GitHub Actions.



\## Planned architecture



```mermaid

flowchart LR

&#x20;   Client\["Client: curl or Postman"]

&#x20;   Cognito\["Amazon Cognito user pool"]

&#x20;   API\["API Gateway REST API with Cognito authorizer"]

&#x20;   Lambda\["AWS Lambda: Python"]

&#x20;   DB\["Amazon DynamoDB: notes table"]

&#x20;   Logs\["Amazon CloudWatch"]

&#x20;   Actions\["GitHub Actions"]

&#x20;   TF\["Terraform"]



&#x20;   Client -->|Sign in| Cognito

&#x20;   Cognito -->|Return JWT| Client

&#x20;   Client -->|HTTPS request with JWT| API

&#x20;   Cognito -.->|User pool for authorizer| API

&#x20;   API -->|Invoke| Lambda

&#x20;   Lambda -->|Read and write notes| DB

&#x20;   API -.->|Access logs| Logs

&#x20;   Lambda -.->|Function logs| Logs

&#x20;   Actions -->|Plan and apply| TF

&#x20;   TF -.->|Provisions| Cognito

&#x20;   TF -.->|Provisions| API

&#x20;   TF -.->|Provisions| Lambda

&#x20;   TF -.->|Provisions| DB

```



\## Planned endpoints



| Method | Path | Purpose |

| --- | --- | --- |

| POST | `/notes` | Create a note |

| GET | `/notes` | List the caller's notes |

| GET | `/notes/{id}` | Get one note |

| PUT | `/notes/{id}` | Update a note |

| DELETE | `/notes/{id}` | Delete a note |



\## Repository layout



\- `infra/`: Terraform configuration

\- `src/handlers/`: Lambda handler code

\- `docs/`: Screenshots and supporting documentation

\- `.github/workflows/`: GitHub Actions workflows





