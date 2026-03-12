# Railway Networking Guide

## Public Domains (HTTP/HTTPS)

### Railway-Generated Domains

```bash
railway domain    # Generates <random>.up.railway.app
```

SSL certificates are automatic — no configuration needed.

### Custom Domains

```bash
railway domain api.example.com
```

Or via API:
```graphql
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

**DNS Setup:**
1. After adding the domain, Railway provides DNS records
2. Add a CNAME record pointing to Railway's domain
3. SSL certificate auto-provisions once DNS propagates

**Check domain status:**
```graphql
query {
  domainStatus(id: "domain-id", projectId: "project-id") {
    status
    certificateStatus
    dnsRecords { type hostlabel value }
  }
}
```

### Target Port

If your app doesn't listen on the `PORT` environment variable, set a target port:

```graphql
mutation {
  customDomainUpdate(id: "domain-id", environmentId: "env-id", targetPort: 3000)
}
```

Or set the `PORT` variable to match your app's listening port.

## Private Networking (Service-to-Service)

All services within a project can communicate over a private network using internal DNS:

```
<service-name>.railway.internal
```

**Examples:**
```bash
# API connecting to PostgreSQL
DATABASE_URL=postgres://user:pass@postgres.railway.internal:5432/db

# Frontend connecting to API
API_URL=http://api.railway.internal:8080

# Worker connecting to Redis
REDIS_URL=redis://redis.railway.internal:6379
```

**Key facts:**
- No configuration needed — private networking is automatic
- Zero internet roundtrip — traffic stays within Railway's network
- No SSL needed for internal connections
- Service names are based on the service name in Railway (lowercase, hyphens)
- **IPv6 note:** Environments created before October 16, 2025 resolve `.railway.internal` to IPv6 only. Newer environments resolve to both IPv4 and IPv6. If your client fails to connect over private networking, ensure it supports IPv6 or use a newer environment

**Best practice:** Always use private networking for service-to-service and service-to-database connections. Only use public domains for external-facing services.

## TCP Proxy (Non-HTTP)

For exposing non-HTTP services (databases, game servers, MQTT) to the internet:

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

This returns an external `domain:proxyPort` pair for external connections.

```bash
# Connect externally to Railway PostgreSQL
psql "postgres://user:pass@roundhouse.proxy.rlwy.net:12345/db"
```

**Delete when not needed:**
```graphql
mutation { tcpProxyDelete(id: "proxy-id") }
```

**Security tip:** Only create TCP proxies when external access is genuinely required. Use private networking for all internal communication.

## Static Outbound IPs

For services that need to allowlist outbound IPs (connecting to external firewalled services):

```graphql
# Create egress gateway
mutation {
  egressGatewayAssociationCreate(input: {
    environmentId: "env-id"
    serviceId: "service-id"
  }) {
    ipAddress
  }
}
```

This provides a static IP that your service's outbound traffic will route through.

## PORT Environment Variable

Railway injects a `PORT` variable that your app should listen on:

```javascript
// Node.js
const port = process.env.PORT || 3000;
app.listen(port);
```

```python
# Python (FastAPI/Uvicorn)
import os
port = int(os.environ.get("PORT", 8000))
uvicorn.run(app, host="0.0.0.0", port=port)
```

```go
// Go
port := os.Getenv("PORT")
if port == "" {
    port = "8080"
}
http.ListenAndServe(":"+port, handler)
```

**Common mistake:** Hardcoding a port instead of reading `PORT`. This causes health checks to fail and the service to be unreachable.

## Networking Patterns

### API Gateway + Microservices

```
Internet → api-gateway (public domain)
               ├── user-service.railway.internal:8080
               ├── order-service.railway.internal:8080
               └── payment-service.railway.internal:8080
```

Only the gateway has a public domain. Microservices communicate privately.

### Web App + API + Database

```
Internet → frontend (public domain)
           api (public domain)
               └── postgres.railway.internal:5432 (private)
```

### Worker Pattern

```
Internet → api (public domain)
               ├── redis.railway.internal:6379 (private, job queue)
               └── worker (no domain, pulls from Redis)
```

Workers don't need public domains — they pull work from queues.
