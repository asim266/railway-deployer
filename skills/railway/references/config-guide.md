# Railway Config as Code Reference

Railway supports `railway.toml` or `railway.json` files in your repo root. **Config in code always overrides dashboard settings.**

## railway.toml

```toml
[build]
builder = "RAILPACK"                # "RAILPACK" (default) or "DOCKERFILE"
buildCommand = "npm run build"      # Custom build command
dockerfilePath = "Dockerfile.prod"  # Non-standard Dockerfile path (when builder=DOCKERFILE)
watchPatterns = ["src/**", "package.json"]  # Only trigger deploy when these files change
railpackVersion = "1.0.0"          # Pin Railpack version

[deploy]
startCommand = "npm start"
preDeployCommand = "npx prisma migrate deploy"  # Runs BEFORE container starts
healthcheckPath = "/health"
healthcheckTimeout = 300                         # Seconds (default: 300)
restartPolicyType = "ON_FAILURE"                 # ON_FAILURE | ALWAYS | NEVER
restartPolicyMaxRetries = 5
cronSchedule = "0 */6 * * *"                    # Cron expression for scheduled jobs
drainingSeconds = 30                             # SIGTERM to SIGKILL wait time
overlapSeconds = 10                              # Overlap between old/new deployment

# Multi-region scaling
[deploy.multiRegionConfig."us-west2"]
numReplicas = 2

[deploy.multiRegionConfig."europe-west4-drams3a"]
numReplicas = 1

# Environment-specific overrides
[environments.staging.build]
buildCommand = "npm run build:staging"

[environments.staging.deploy]
startCommand = "npm run start:staging"
healthcheckPath = "/health"

# PR environment config
[environments.pr.deploy]
startCommand = "npm run start:dev"
```

## railway.json

Equivalent JSON format:

```json
{
  "$schema": "https://railway.com/railway.schema.json",
  "build": {
    "builder": "RAILPACK",
    "buildCommand": "npm run build",
    "watchPatterns": ["src/**", "package.json"]
  },
  "deploy": {
    "startCommand": "npm start",
    "preDeployCommand": "npx prisma migrate deploy",
    "healthcheckPath": "/health",
    "healthcheckTimeout": 300,
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 5,
    "drainingSeconds": 30
  },
  "environments": {
    "staging": {
      "deploy": {
        "startCommand": "npm run start:staging"
      }
    }
  }
}
```

## Build Configuration

### Builder Types

**RAILPACK (default):** Auto-detects your language/framework and builds accordingly. Supports Node.js, Python, Go, Rust, Ruby, Java, PHP, .NET, and more.

**DOCKERFILE:** Uses your Dockerfile. Set `dockerfilePath` if it's not at the repo root.

```toml
[build]
builder = "DOCKERFILE"
dockerfilePath = "docker/Dockerfile.prod"
```

### Watch Patterns

Control when deploys trigger based on file changes:

```toml
[build]
# Only deploy when these files change
watchPatterns = [
  "src/**",
  "package.json",
  "package-lock.json",
  "prisma/**"
]
```

Useful for monorepos where multiple services share one repo.

## Deploy Configuration

### Health Checks

```toml
[deploy]
healthcheckPath = "/health"    # Must return HTTP 200
healthcheckTimeout = 300       # Seconds before deploy is marked failed
```

- Health checks run at deploy time, not continuously
- Railway queries from `healthcheck.railway.app` — allowlist this hostname if filtering
- Your app must listen on `PORT` environment variable
- Services with volumes may experience brief downtime during deploys

### Restart Policies

| Policy | Behavior | Use Case |
|--------|----------|----------|
| `ON_FAILURE` | Restart on non-zero exit | Web servers, APIs |
| `ALWAYS` | Always restart | Workers, consumers |
| `NEVER` | Don't restart | One-off jobs, cron |

```toml
[deploy]
restartPolicyType = "ON_FAILURE"
restartPolicyMaxRetries = 5       # Max restarts before giving up
```

### Cron Jobs

```toml
[deploy]
cronSchedule = "0 3 * * *"      # Daily at 3 AM UTC
restartPolicyType = "NEVER"      # Don't restart after completion
```

Standard cron syntax: `minute hour day month weekday`

### Graceful Shutdown

```toml
[deploy]
drainingSeconds = 30    # Time between SIGTERM and SIGKILL
```

Your app should handle SIGTERM to finish in-flight requests:

```javascript
// Node.js example
process.on('SIGTERM', () => {
  console.log('SIGTERM received, draining...');
  server.close(() => process.exit(0));
});
```

### Pre-Deploy Commands

Run commands before the new deployment starts (useful for migrations):

```toml
[deploy]
preDeployCommand = "npx prisma migrate deploy"
```

**Note:** Pre-deploy commands cannot access volumes (volumes mount at runtime only).

## Environment Overrides

Override any build/deploy setting per environment:

```toml
# Default (production)
[deploy]
startCommand = "node server.js"

# Staging overrides
[environments.staging.deploy]
startCommand = "node server.js --verbose"

# PR environment overrides
[environments.pr.deploy]
startCommand = "node server.js --debug"
healthcheckTimeout = 60
```

## Common Configurations

### Node.js API

```toml
[build]
buildCommand = "npm ci && npm run build"

[deploy]
startCommand = "node dist/server.js"
healthcheckPath = "/health"
restartPolicyType = "ON_FAILURE"
restartPolicyMaxRetries = 3
drainingSeconds = 30
```

### Python (Django/FastAPI)

```toml
[build]
buildCommand = "pip install -r requirements.txt"

[deploy]
startCommand = "gunicorn app:app --bind 0.0.0.0:$PORT"
healthcheckPath = "/health"
restartPolicyType = "ON_FAILURE"
preDeployCommand = "python manage.py migrate"
```

### Go Binary

```toml
[build]
buildCommand = "go build -o /app/server ./cmd/server"

[deploy]
startCommand = "/app/server"
healthcheckPath = "/health"
restartPolicyType = "ON_FAILURE"
```

### Static Site (with Caddy)

```toml
[build]
builder = "DOCKERFILE"
dockerfilePath = "Dockerfile"

[deploy]
startCommand = "caddy file-server --root /srv --listen :$PORT"
healthcheckPath = "/"
```
