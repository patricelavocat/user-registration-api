# Architecture
![img.png](img.png)

# Registration user process
```mermaid
sequenceDiagram
    participant User
    participant API
    participant Celery
    participant CeleryWorker
    participant DB
    participant Redis
    participant EmailService

    User->>API: POST /users/register
    API->>DB: try to create user
    alt user already exists
        API-->>User: 400 User already exists
    else wrong request format
        API-->>User: 422 Unprocessable entity
    else too many requests
        API-->>User: 429 Too many requests
    else OK
        API->>DB: create user (inactive)
        API->>DB: create activation code
        API->>Celery: enqueue email task
        Celery->>Redis: store task
        API-->>User: 201 Created
        CeleryWorker->>Redis: fetch task
        CeleryWorker->>EmailService: send email
    end

    User->>API: POST /users/register/confirm
    API->>DB: try to activate user
    alt wrong credentials
        API->>User: 401 Unauthorized
    else wrong code or expired
        API->>User: 400 Activation code wrong or expired
    else wrong request format
        API-->>User: 422 Unprocessable entity
    else too many requests
        API-->>User: 429 Too many requests
    else OK
        API->>DB: activate user
        API-->>User: 200 OK
    end

```

# Healthcheck & metrics
```mermaid
sequenceDiagram
    participant Internal
    participant API

    Internal->>API: GET /status
    API-->>Internal: 200 OK

    Internal->>API: GET /metrics
    API-->>Internal: 200 OK
```
