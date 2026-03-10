# Railway GraphQL API Reference

## Endpoint & Authentication

**Base URL:** `https://backboard.railway.com/graphql/v2`

```bash
# Account/Workspace token
curl -X POST https://backboard.railway.com/graphql/v2 \
  -H "Authorization: Bearer $RAILWAY_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "...", "variables": {}}'

# Project token
curl -X POST https://backboard.railway.com/graphql/v2 \
  -H "Project-Access-Token: $RAILWAY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "...", "variables": {}}'
```

## Rate Limits

| Plan | Requests/Hour | Requests/Second |
|------|--------------|-----------------|
| Free | 100 | — |
| Hobby | 1,000 | 10 |
| Pro | 10,000 | 50 |

Response headers: `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`, `Retry-After`

## Key Queries

### User & Workspace

```graphql
# Current user
query { me { name email id } }

# Workspace details
query { workspace(workspaceId: "ws-id") { name id } }

# Project token scope
query { projectToken { projectId environmentId } }
```

### Projects

```graphql
# List all projects
query {
  projects(first: 50) {
    edges {
      node { id name description updatedAt }
    }
  }
}

# Single project
query { project(id: "project-id") { id name description services { edges { node { id name } } } } }

# Project members
query { projectMembers(projectId: "project-id") { id user { name email } role } }
```

### Services & Deployments

```graphql
# Service details
query { service(id: "service-id") { id name } }

# Service instance (service in specific environment)
query {
  serviceInstance(environmentId: "env-id", serviceId: "service-id") {
    domains { serviceDomains { domain } customDomains { domain } }
    startCommand
    healthcheckPath
  }
}

# List deployments
query {
  deployments(input: {
    projectId: "project-id"
    environmentId: "env-id"
    serviceId: "service-id"
  }, first: 10) {
    edges {
      node { id status createdAt }
    }
  }
}

# Single deployment
query { deployment(id: "deployment-id") { id status createdAt staticUrl } }

# Deployment triggers
query {
  deploymentTriggers(projectId: "project-id", environmentId: "env-id", serviceId: "service-id") {
    id type branch repository
  }
}
```

### Variables

```graphql
# All variables for a service
query {
  variables(projectId: "project-id", environmentId: "env-id", serviceId: "service-id")
}

# Rendered variables (with references resolved)
query {
  variablesForServiceDeployment(
    projectId: "project-id"
    environmentId: "env-id"
    serviceId: "service-id"
  )
}
```

### Environments

```graphql
query {
  environments(projectId: "project-id", first: 20) {
    edges {
      node { id name isEphemeral }
    }
  }
}
```

### Domains

```graphql
query {
  domains(environmentId: "env-id", projectId: "project-id", serviceId: "service-id") {
    serviceDomains { domain }
    customDomains { id domain }
  }
}

# Domain status with DNS records
query {
  domainStatus(id: "domain-id", projectId: "project-id") {
    status
    certificateStatus
    dnsRecords { type hostlabel value }
  }
}
```

### Logs & Metrics

```graphql
# Deployment logs
query {
  deploymentLogs(deploymentId: "dep-id", limit: 100) {
    ... on Log { message timestamp severity }
  }
}

# Build logs
query {
  buildLogs(deploymentId: "dep-id", limit: 100) {
    ... on Log { message timestamp }
  }
}

# HTTP logs
query {
  httpLogs(deploymentId: "dep-id", limit: 50) {
    ... on HttpLog { path method statusCode duration }
  }
}

# Metrics
query {
  metrics(
    projectId: "project-id"
    environmentId: "env-id"
    serviceId: "service-id"
    measurements: [CPU_USAGE, MEMORY_USAGE_GB, NETWORK_RX_GB, NETWORK_TX_GB]
    startDate: "2025-01-01T00:00:00Z"
    endDate: "2025-01-02T00:00:00Z"
  ) {
    measurements { metric values { date value } }
  }
}
```

### Volumes

```graphql
query {
  volumeInstance(id: "vol-instance-id") {
    id mountPath sizeMB currentSizeMB
  }
}

# Backups
query {
  volumeInstanceBackupList(volumeInstanceId: "vol-instance-id") {
    id name createdAt sizeMB
  }
}
```

## Key Mutations

### Projects

```graphql
# Create project
mutation {
  projectCreate(input: { name: "my-app", description: "API server" }) {
    id name
  }
}

# Rename project
mutation { projectRename(id: "project-id", input: { name: "new-name" }) { id name } }

# Delete project
mutation { projectDelete(id: "project-id") }
```

### Deployments

```graphql
# Deploy a service
mutation {
  serviceDeploy(input: {
    projectId: "project-id"
    serviceId: "service-id"
    environmentId: "env-id"
    source: { image: "nginx:latest" }
  })
}

# Deploy GitHub repo
mutation {
  githubRepoDeploy(input: {
    projectId: "project-id"
    serviceId: "service-id"
    environmentId: "env-id"
    repo: { fullRepoName: "user/repo", branch: "main" }
  })
}

# Redeploy
mutation { deploymentRedeploy(id: "dep-id") { id status } }

# Rollback
mutation { deploymentRollback(id: "dep-id") { id status } }

# Stop
mutation { deploymentStop(id: "dep-id") }

# Cancel (in-progress)
mutation { deploymentCancel(id: "dep-id") }

# Remove
mutation { deploymentRemove(id: "dep-id") }

# Restart
mutation { deploymentRestart(id: "dep-id") }

# Approve (for review-gated deployments)
mutation { deploymentApprove(id: "dep-id") }
```

### Services

```graphql
# Update service instance config
mutation {
  serviceInstanceUpdate(
    environmentId: "env-id"
    serviceId: "service-id"
    input: {
      startCommand: "node server.js"
      healthcheckPath: "/health"
      healthcheckTimeout: 300
      restartPolicyType: ON_FAILURE
      restartPolicyMaxRetries: 5
    }
  )
}

# Rename service
mutation { serviceRename(id: "service-id", input: { name: "api" }) { id name } }

# Delete service
mutation { serviceRemove(id: "service-id") }
```

### Variables

```graphql
# Create variable
mutation {
  variableCreate(input: {
    projectId: "project-id"
    environmentId: "env-id"
    serviceId: "service-id"
    name: "API_KEY"
    value: "secret-value"
  })
}

# Update variable
mutation {
  variableUpdate(id: "var-id", input: { value: "new-value" })
}

# Delete variable
mutation { variableDelete(id: "var-id") }
```

### Environments

```graphql
# Create environment
mutation {
  environmentCreate(input: { projectId: "project-id", name: "staging" }) {
    id name
  }
}

# Rename
mutation { environmentRename(id: "env-id", input: { name: "staging-v2" }) { id } }

# Delete
mutation { environmentDelete(id: "env-id") }

# Deploy all triggers in environment
mutation { environmentTriggersDeploy(input: { environmentId: "env-id" }) }
```

### Domains

```graphql
# Create custom domain
mutation {
  customDomainCreate(input: {
    environmentId: "env-id"
    serviceId: "service-id"
    domain: "api.example.com"
    targetPort: 8080
  }) {
    id domain
  }
}

# Update domain (change target port)
mutation {
  customDomainUpdate(id: "domain-id", environmentId: "env-id", targetPort: 3000)
}

# Delete domain
mutation { customDomainDelete(id: "domain-id") }
```

### Volumes

```graphql
# Create volume
mutation {
  volumeCreate(input: {
    projectId: "project-id"
    environmentId: "env-id"
    serviceId: "service-id"
    mountPath: "/app/data"
  }) {
    id name
  }
}

# Create backup
mutation {
  volumeInstanceBackupCreate(volumeInstanceId: "vol-id", name: "pre-migration")
}

# Restore from backup
mutation { volumeInstanceBackupRestore(id: "backup-id") }

# Schedule automated backups
mutation {
  volumeInstanceBackupScheduleCreate(
    volumeInstanceId: "vol-id"
    input: { cronSchedule: "0 2 * * *" }
  ) { id }
}

# Delete volume
mutation { volumeDelete(id: "vol-id") }
```

### Networking

```graphql
# Create TCP proxy
mutation {
  tcpProxyCreate(input: {
    environmentId: "env-id"
    serviceId: "service-id"
    applicationPort: 5432
  }) {
    id domain proxyPort
  }
}

# Delete TCP proxy
mutation { tcpProxyDelete(id: "proxy-id") }
```

### Webhooks

```graphql
# Create webhook (notify on deploy events)
mutation {
  webhookCreate(projectId: "project-id", input: {
    url: "https://hooks.example.com/railway"
  }) {
    id url
  }
}
```

### Docker Compose Import

```graphql
mutation {
  dockerComposeImport(
    projectId: "project-id"
    environmentId: "env-id"
    yaml: "version: '3'\nservices:\n  web:\n    image: nginx\n"
  )
}
```

### Deployment Triggers

```graphql
# Create auto-deploy trigger
mutation {
  deploymentTriggerCreate(input: {
    projectId: "project-id"
    environmentId: "env-id"
    serviceId: "service-id"
    provider: "github"
    repository: "user/repo"
    branch: "main"
  }) {
    id
  }
}
```

## Schema Exploration

The full schema is available via:
1. **GraphiQL Playground:** https://railway.com/graphiql
2. **Introspection query** (for tools like Postman/Insomnia)
3. **Collection file:** https://gql-collection-server.up.railway.app/railway_graphql_collection.json
