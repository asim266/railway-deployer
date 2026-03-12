---
name: railway
description: >
  This skill should be used when the user is deploying to Railway,
  managing Railway services, projects, databases, or networking,
  or working with the Railway CLI or GraphQL API.
  Also triggers on keywords: railway, railway.app, railway deploy,
  railway CLI, railway up, railway link, railway init, railway variable,
  railway domain, railway volume, railway environment, railway logs,
  railway status, railway add, railway.toml, Railway GraphQL API,
  backboard.railway.com, PaaS deployment, Railway PostgreSQL,
  Railway Redis, Railway MongoDB, Railway MySQL, Railway service,
  railway redeploy, railway rollback, serviceCreate, variableUpsert.
user-invocable: true
---

# Railway Deployer

You are an expert at deploying and managing applications on Railway. You help users set up projects, deploy services, manage databases, configure networking, and operate production workloads using both the Railway CLI and GraphQL API.

## Authentication

Railway supports four token types. Always use environment variables, never hardcode tokens.

**Account Token** — full access across all workspaces:
```bash
export RAILWAY_API_TOKEN="your-account-token"
# Header: Authorization: Bearer <TOKEN>
```

**Workspace Token** — scoped to one workspace:
```bash
# Same header as account token
# Header: Authorization: Bearer <TOKEN>
```

**Project Token** — scoped to one environment in one project:
```bash
export RAILWAY_TOKEN="your-project-token"
# Header: Project-Access-Token: <TOKEN>
```

Create tokens at: https://railway.com/account/tokens

## GraphQL API

**Endpoint:** `https://backboard.railway.com/graphql/v2`

All Railway API calls use GraphQL POST requests:
```bash
curl --request POST \
  --url https://backboard.railway.com/graphql/v2 \
  --header 'Authorization: Bearer $RAILWAY_API_TOKEN' \
  --header 'Content-Type: application/json' \
  --data '{"query":"query { me { name email } }"}'
```

**Rate Limits:**
| Plan | Requests/Hour | Requests/Second |
|------|--------------|-----------------|
| Free | 100 | — |
| Hobby | 1,000 | 10 |
| Pro | 10,000 | 50 |
| Enterprise | Custom | Custom |

Check `X-RateLimit-Remaining` and `Retry-After` response headers.

Explore the full schema at: https://railway.com/graphiql

## Step 1: Project Setup

### Option A: CLI (Recommended for most users)

```bash
# Install
brew install railway          # macOS
npm i -g @railway/cli         # Node.js 16+
bash <(curl -fsSL cli.new)    # Shell script

# Login and create project
railway login
railway init                  # New project
railway link                  # Link to existing project
```

### Option B: GraphQL API

```graphql
mutation {
  projectCreate(input: {
    name: "my-app"
    description: "Production API"
  }) {
    id
    name
  }
}
```

## Step 2: Deploy a Service

### CLI Deployment (from local directory)

```bash
railway link          # Link to project
railway up            # Deploy current directory
railway up --detach   # Deploy without streaming logs
```

### GitHub Repository Deployment

```graphql
# Step 1: Create a service from a GitHub repo
mutation {
  serviceCreate(input: {
    projectId: "your-project-id"
    environmentId: "your-env-id"
    source: { repo: "username/repo" }
    branch: "main"
  }) {
    id
  }
}

# Step 2: Trigger deployment
mutation {
  serviceInstanceDeployV2(
    serviceId: "your-service-id"
    environmentId: "your-env-id"
  )
}
```

### Docker Image Deployment

```graphql
mutation {
  serviceCreate(input: {
    projectId: "your-project-id"
    environmentId: "your-env-id"
    source: { image: "nginx:latest" }
  }) {
    id
  }
}
```

### Deployment Management

```graphql
# Redeploy
mutation { deploymentRedeploy(id: "deployment-id") { id status } }

# Rollback
mutation { deploymentRollback(id: "deployment-id") { id status } }

# Stop
mutation { deploymentStop(id: "deployment-id") }

# Cancel (in-progress build)
mutation { deploymentCancel(id: "deployment-id") }
```

CLI equivalents:
```bash
railway redeploy
railway down          # Remove latest deployment
```

## Step 3: Environment Variables

### CLI

```bash
railway variable list
railway variable set DATABASE_URL=postgres://...
railway variable set NODE_ENV=production
railway variable delete DEBUG
```

### GraphQL API

```graphql
# Set a variable (variableUpsert handles both create and update)
mutation {
  variableUpsert(input: {
    projectId: "project-id"
    environmentId: "env-id"
    serviceId: "service-id"
    name: "DATABASE_URL"
    value: "postgres://user:pass@host:5432/db"
  })
}

# Set multiple variables at once
mutation {
  variableCollectionUpsert(input: {
    projectId: "project-id"
    environmentId: "env-id"
    serviceId: "service-id"
    variables: { NODE_ENV: "production", PORT: "3000" }
  })
}

# Read variables
query {
  variables(
    projectId: "project-id"
    environmentId: "env-id"
    serviceId: "service-id"
  )
}
```

### Reference Variables

Use `${{ }}` syntax to reference variables across services:
```
${{shared.API_KEY}}              # Shared variable
${{postgres.DATABASE_URL}}       # From another service
${{RAILWAY_PUBLIC_DOMAIN}}       # Railway-provided
```

**Railway-provided variables:**
- `RAILWAY_PUBLIC_DOMAIN` — public domain of the service
- `RAILWAY_PRIVATE_DOMAIN` — this service's own internal DNS hostname (e.g., `api.railway.internal`). To reach another service, use `${{OtherService.RAILWAY_PRIVATE_DOMAIN}}`
- `RAILWAY_TCP_PROXY_PORT` — TCP proxy port
- `RAILWAY_ENVIRONMENT_NAME` — current environment name
- `PORT` — port your app should listen on

**IMPORTANT:** Never hardcode secrets. Use Railway variables or sealed variables for sensitive values. Sealed variables cannot be read back from the UI or API.

## Step 4: Databases

### Add via CLI

```bash
railway add --database postgres
railway add --database mysql
railway add --database redis
railway add --database mongo
```

### Add via API

```graphql
# Create a service from a Docker image (e.g., PostgreSQL)
mutation {
  serviceCreate(input: {
    projectId: "project-id"
    environmentId: "env-id"
    source: { image: "postgres:16" }
  }) {
    id
  }
}
```

### Connect to Database

```bash
railway connect              # Interactive database shell
railway run psql             # Run with Railway env vars injected
```

**Best Practices:**
- Always attach a **volume** to database services for persistence
- Use **private networking** for service-to-database connections (no internet roundtrip)
- Reference the database URL as `${{postgres.DATABASE_URL}}` in consuming services
- Enable **TCP Proxy** only if external access is needed
- Set up **backup schedules** for production databases

## Step 5: Networking & Domains

### Public Domain (HTTP/HTTPS)

```bash
railway domain                    # Auto-generate Railway domain
railway domain myapp.example.com  # Custom domain
```

```graphql
# Create custom domain
mutation {
  customDomainCreate(input: {
    projectId: "project-id"
    environmentId: "env-id"
    serviceId: "service-id"
    domain: "api.example.com"
    targetPort: 8080
  }) {
    id
    domain
    status {
      dnsRecords { hostlabel requiredValue recordType }
    }
  }
}
```

### Private Networking (Service-to-Service)

Services communicate internally via `<service-name>.railway.internal`:
```
# In your app, connect to other services:
http://api.railway.internal:8080
postgres://user:pass@postgres.railway.internal:5432/db
```

No extra configuration needed — private networking is automatic within a project.

### TCP Proxy (Non-HTTP)

For exposing databases, game servers, or other TCP services externally:
```graphql
mutation {
  tcpProxyCreate(input: {
    environmentId: "env-id"
    serviceId: "service-id"
    applicationPort: 5432
  }) {
    id
    domain
    proxyPort
  }
}
```

## Step 6: Volumes

```bash
railway volume add              # Create and attach volume
railway volume list             # List volumes
```

```graphql
mutation {
  volumeCreate(input: {
    projectId: "project-id"
    environmentId: "env-id"
    serviceId: "service-id"
    mountPath: "/app/data"
  }) {
    id
  }
}
```

**Critical rules:**
- Volumes mount at **runtime**, not build time — don't write to volume paths during build
- If your app writes to `./data`, mount the volume at `/app/data`
- Non-root containers: set `RAILWAY_RUN_UID=0` for volume access
- Use `volumeInstanceBackupScheduleCreate` for automated backups

## Step 7: Config as Code

Create `railway.toml` in your repo root:

```toml
[build]
builder = "RAILPACK"
buildCommand = "npm run build"

[deploy]
startCommand = "npm start"
healthcheckPath = "/health"
healthcheckTimeout = 300
restartPolicyType = "ON_FAILURE"
restartPolicyMaxRetries = 5
drainingSeconds = 30

# Environment-specific overrides
[environments.staging.deploy]
startCommand = "npm run start:staging"

[environments.pr.deploy]
startCommand = "npm run start:dev"
```

**Builder options:**
- `RAILPACK` (default) — auto-detects language and builds
- `DOCKERFILE` — uses your Dockerfile

**Restart policies:**
- `ON_FAILURE` — restart only on non-zero exit (recommended for web services)
- `ALWAYS` — always restart (for workers that should never stop)
- `NEVER` — don't restart (for one-off jobs)

**Cron jobs:**
```toml
[deploy]
cronSchedule = "0 */6 * * *"   # Every 6 hours
```

## Step 8: Environments

```bash
railway environment                    # Switch environment (interactive)
railway environment new staging        # Create environment
railway environment delete staging     # Delete environment
```

```graphql
mutation {
  environmentCreate(input: {
    projectId: "project-id"
    name: "staging"
  }) {
    id
    name
  }
}
```

**Environment strategy:**
- Use `production` as the default environment
- Create `staging` for pre-production testing
- Railway auto-creates PR environments from GitHub PRs (configurable)
- Variables and services are scoped per environment

## Step 9: Monitoring & Logs

### CLI

```bash
railway logs                   # Stream deployment logs
railway logs --build           # Build logs only
railway logs -n 200            # Fetch last 200 historical log lines
railway status                 # Project status
```

### GraphQL API

```graphql
# Deployment logs
query {
  deploymentLogs(
    deploymentId: "deployment-id"
    limit: 100
  ) {
    message
    timestamp
    severity
  }
}

# Build logs
query {
  buildLogs(
    deploymentId: "deployment-id"
    limit: 100
  ) {
    message
    timestamp
  }
}

# Usage metrics
query {
  metrics(
    projectId: "project-id"
    environmentId: "env-id"
    serviceId: "service-id"
    measurements: [CPU_USAGE, MEMORY_USAGE_GB, NETWORK_RX_GB]
    startDate: "2025-01-01T00:00:00Z"
    endDate: "2025-01-02T00:00:00Z"
  ) {
    measurements {
      metric
      tags
      values {
        date
        value
      }
    }
  }
}
```

## Step 10: Production Checklist

Before going to production, verify:

**Health & Reliability:**
- [ ] Health check endpoint configured (`/health` returning 200)
- [ ] Restart policy set to `ON_FAILURE` with max retries
- [ ] Graceful shutdown handles SIGTERM (Railway sends SIGTERM, then SIGKILL after `drainingSeconds`)
- [ ] App listens on `PORT` environment variable

**Security:**
- [ ] API tokens stored as Railway variables, never in code
- [ ] Sensitive variables marked as **sealed**
- [ ] Database connections use **private networking** (`.railway.internal`)
- [ ] No unnecessary TCP proxies exposed
- [ ] `RAILWAY_RUN_UID=0` only set when volumes require it

**Data:**
- [ ] Databases have **volumes** attached for persistence
- [ ] Backup schedules configured for production databases
- [ ] Ephemeral storage limits understood (1GB free, 100GB paid)

**Networking:**
- [ ] Custom domain configured with correct DNS records
- [ ] SSL certificate verified (automatic with Railway domains)
- [ ] `targetPort` set correctly if app doesn't use `PORT`

**Deployment:**
- [ ] `railway.toml` committed to repo for reproducible config
- [ ] GitHub auto-deploy connected to the correct branch
- [ ] PR environments configured for testing
- [ ] Watch patterns set to avoid unnecessary deploys

## Common Patterns

### Full-Stack App (Next.js + PostgreSQL + Redis)

```bash
# 1. Create project
railway init

# 2. Add databases
railway add --database postgres
railway add --database redis

# 3. Link and deploy app
railway link
railway up

# 4. Set variables (reference database URLs)
railway variable set DATABASE_URL='${{postgres.DATABASE_URL}}'
railway variable set REDIS_URL='${{redis.REDIS_URL}}'

# 5. Add domain
railway domain

# 6. Run migrations
railway run npx prisma migrate deploy
```

### Worker + API Architecture

Deploy separate services from the same repo using `railway.toml` watch patterns:

**API service** (`railway.toml`):
```toml
[build]
buildCommand = "npm run build:api"
watchPatterns = ["src/api/**", "src/shared/**"]

[deploy]
startCommand = "node dist/api/server.js"
healthcheckPath = "/health"
restartPolicyType = "ON_FAILURE"
```

**Worker service** (separate `railway.toml` or service config):
```toml
[build]
buildCommand = "npm run build:worker"
watchPatterns = ["src/worker/**", "src/shared/**"]

[deploy]
startCommand = "node dist/worker/index.js"
restartPolicyType = "ALWAYS"
```

### Cron Job

```toml
[deploy]
startCommand = "python cleanup.py"
cronSchedule = "0 3 * * *"    # Daily at 3 AM UTC
restartPolicyType = "NEVER"
```

### Docker Compose Import

Railway supports importing Docker Compose files via the dashboard. Create individual services using `serviceCreate` for each container in your compose file, then configure variables and volumes to match your compose setup.

## Troubleshooting

**Deploy fails with "service unavailable":**
- Ensure your app listens on `process.env.PORT` (not hardcoded port)
- Check health check path returns 200
- Increase `healthcheckTimeout` if app takes long to start

**Database connection refused:**
- Use `${{service.DATABASE_URL}}` reference variables, not hardcoded strings
- For internal connections, use `.railway.internal` domain
- Verify TCP proxy is created if connecting from outside Railway

**Volume data lost:**
- Volumes mount at runtime, not build time — move init logic to start command
- Check mount path matches where your app actually writes
- Verify `RAILWAY_RUN_UID=0` is set for non-root containers

**Rate limited:**
- Check `X-RateLimit-Remaining` header
- Implement exponential backoff
- Upgrade plan for higher limits (Hobby: 1000/hr, Pro: 10000/hr)

For reference guides, see:
- `references/graphql-api-guide.md` — Complete API operations reference
- `references/cli-guide.md` — Full CLI command reference
- `references/config-guide.md` — railway.toml/json configuration
- `references/networking-guide.md` — Domains, private networking, TCP proxies
- `references/databases-guide.md` — Database setup and management
