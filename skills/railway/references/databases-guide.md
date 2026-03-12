# Railway Databases Guide

## Supported Databases

### Official Templates (One-Click)

| Database | CLI Command | Default Port |
|----------|-------------|-------------|
| PostgreSQL | `railway add --database postgres` | 5432 |
| MySQL | `railway add --database mysql` | 3306 |
| Redis | `railway add --database redis` | 6379 |
| MongoDB | `railway add --database mongo` | 27017 |

### Community Templates

Available via the template marketplace: ClickHouse, CockroachDB, Cassandra, TimescaleDB, InfluxDB, Neo4j, and more.

### Custom (Docker Image)

Deploy any database as a Docker image:
```graphql
mutation {
  serviceDeploy(input: {
    projectId: "project-id"
    serviceId: "service-id"
    environmentId: "env-id"
    source: { image: "postgres:16-alpine" }
  })
}
```

## Setup Checklist

### 1. Add the Database

```bash
railway add --database postgres
```

### 2. Attach a Volume (Critical)

Railway services use ephemeral storage by default. Without a volume, **database data is lost on every deploy**.

```bash
railway volume add
# Mount path: /var/lib/postgresql/data (PostgreSQL)
# Mount path: /data (Redis with persistence)
# Mount path: /data/db (MongoDB)
# Mount path: /var/lib/mysql (MySQL)
```

### 3. Reference Connection Variables

In your application service, reference the database URL:

```bash
railway variable set DATABASE_URL='${{postgres.DATABASE_URL}}'
```

Or use individual components:
```
PGHOST=${{ postgres.PGHOST }}
PGPORT=${{ postgres.PGPORT }}
PGUSER=${{ postgres.PGUSER }}
PGPASSWORD=${{ postgres.PGPASSWORD }}
PGDATABASE=${{ postgres.PGDATABASE }}
```

### 4. Use Private Networking

Connect via internal DNS (no internet roundtrip):
```
postgres://user:pass@postgres.railway.internal:5432/railway
```

### 5. Configure Backups

```graphql
# Create automated backup schedule
mutation {
  volumeInstanceBackupScheduleCreate(
    volumeInstanceId: "vol-instance-id"
    input: { cronSchedule: "0 2 * * *" }
  ) { id }
}

# Manual backup before risky operations
mutation {
  volumeInstanceBackupCreate(
    volumeInstanceId: "vol-instance-id"
    name: "pre-migration-backup"
  )
}

# Restore from backup
mutation {
  volumeInstanceBackupRestore(id: "backup-id")
}
```

## Database-Specific Notes

### PostgreSQL

```bash
# Connect interactively
railway connect

# Run migrations
railway run npx prisma migrate deploy
railway run python manage.py migrate
railway run npx knex migrate:latest

# psql access
railway run psql $DATABASE_URL
```

**Volume mount path:** `/var/lib/postgresql/data`

**Recommended image:** `postgres:16-alpine`

### MySQL

```bash
railway connect    # Opens mysql shell
railway run mysql -h $MYSQLHOST -u $MYSQLUSER -p$MYSQLPASSWORD $MYSQLDATABASE
```

**Volume mount path:** `/var/lib/mysql`

**Recommended image:** `mysql:8`

### Redis

```bash
railway connect    # Opens redis-cli
```

For persistence, ensure Redis is configured with AOF or RDB:
```bash
railway variable set REDIS_ARGS="--appendonly yes"
```

**Volume mount path:** `/data`

**Recommended image:** `redis:7-alpine`

### MongoDB

```bash
railway connect    # Opens mongosh
```

**Volume mount path:** `/data/db`

**Recommended image:** `mongo:7`

## External Access

By default, databases are only accessible within the Railway project via private networking. To connect from outside:

### TCP Proxy

```graphql
mutation {
  tcpProxyCreate(input: {
    environmentId: "env-id"
    serviceId: "service-id"
    applicationPort: 5432
  }) {
    domain
    proxyPort
  }
}
```

Then connect externally:
```bash
psql "postgres://user:pass@roundhouse.proxy.rlwy.net:12345/railway"
```

**Security warning:** Only enable TCP proxy when needed. Disable it when not in use:
```graphql
mutation { tcpProxyDelete(id: "proxy-id") }
```

## Connection Pooling

For PostgreSQL with many connections (serverless, high-traffic), add PgBouncer:

```bash
# Deploy PgBouncer as a separate service using Docker image
# Create via dashboard or API: serviceCreate with source: { image: "edoburu/pgbouncer:latest" }

# Configure
railway variable set DATABASE_URL='${{postgres.DATABASE_URL}}'
railway variable set POOL_MODE=transaction
railway variable set MAX_CLIENT_CONN=200
railway variable set DEFAULT_POOL_SIZE=20
```

Then point your app at PgBouncer instead of PostgreSQL directly.

## Production Best Practices

1. **Always attach volumes** — ephemeral storage means data loss on deploy
2. **Use private networking** — faster, more secure than public connections
3. **Set up automated backups** — schedule daily backups minimum
4. **Create manual backups before migrations** — easy rollback if something breaks
5. **Monitor disk usage** — volumes have size limits, resize proactively
6. **Use connection pooling** for PostgreSQL with >50 concurrent connections
7. **Rotate credentials periodically** — manage at the database level (e.g., `ALTER USER` in PostgreSQL)
8. **TCP proxy only when needed** — disable external access when not required
