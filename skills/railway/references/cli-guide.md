# Railway CLI Reference

## Installation

```bash
brew install railway              # macOS (Homebrew)
npm i -g @railway/cli             # Node.js 16+ (all platforms)
bash <(curl -fsSL cli.new)        # macOS, Linux, WSL
scoop install railway             # Windows (Scoop)
```

Update: `railway upgrade`

## Authentication

```bash
railway login                     # Browser-based login
railway login --browserless       # Token-based (SSH/CI)
railway logout
railway whoami                    # Show current user
```

**CI/CD environment variables:**
- `RAILWAY_TOKEN` — project token (scoped to one environment)
- `RAILWAY_API_TOKEN` — account/workspace token (broader access)

## Project Management

| Command | Description |
|---------|-------------|
| `railway init` | Create new project |
| `railway link` | Link directory to existing project |
| `railway unlink` | Disconnect directory from project |
| `railway list` | List all projects |
| `railway status` | Show current project details |
| `railway open` | Open project in browser |
| `railway delete` | Delete project |

## Deployment

| Command | Description |
|---------|-------------|
| `railway up` | Deploy current directory |
| `railway up --detach` | Deploy without streaming logs |
| `railway redeploy` | Re-deploy latest deployment |
| `railway restart` | Restart service instances |
| `railway down` | Remove latest deployment |

## Service Management

| Command | Description |
|---------|-------------|
| `railway add` | Add service interactively |
| `railway add --database postgres` | Add PostgreSQL |
| `railway add --database mysql` | Add MySQL |
| `railway add --database redis` | Add Redis |
| `railway add --database mongodb` | Add MongoDB |
| `railway add --repo user/repo` | Add GitHub repo as service |
| `railway service` | Select/switch active service |
| `railway scale` | Adjust service capacity |

## Variables

| Command | Description |
|---------|-------------|
| `railway variable list` | Show all variables |
| `railway variable set KEY=value` | Set variable |
| `railway variable set K1=v1 K2=v2` | Set multiple variables |
| `railway variable delete KEY` | Delete variable |

## Environments

| Command | Description |
|---------|-------------|
| `railway environment` | Switch environment (interactive) |
| `railway environment new <name>` | Create environment |
| `railway environment delete <name>` | Delete environment |

## Local Development

| Command | Description |
|---------|-------------|
| `railway run <cmd>` | Run command with Railway env vars |
| `railway shell` | Start shell with Railway env vars |
| `railway dev` | Run services locally (Docker) |

Examples:
```bash
railway run npm start              # Node.js with Railway vars
railway run python manage.py runserver  # Django
railway run npx prisma migrate deploy  # Run migrations
railway shell                      # Interactive shell with vars
```

## Domains & Networking

| Command | Description |
|---------|-------------|
| `railway domain` | Generate Railway domain |
| `railway domain example.com` | Add custom domain |

## Volumes

| Command | Description |
|---------|-------------|
| `railway volume add` | Create and attach volume |
| `railway volume list` | List volumes |
| `railway volume delete` | Delete volume |

## Logs & Debugging

| Command | Description |
|---------|-------------|
| `railway logs` | Stream deployment logs |
| `railway logs --build` | Show build logs |
| `railway logs -n 100` | Show last 100 lines |
| `railway ssh` | SSH into service container |
| `railway connect` | Access database shell |

## Functions

| Command | Description |
|---------|-------------|
| `railway functions list` | List functions |
| `railway functions new` | Create function |
| `railway functions push` | Deploy function changes |

## Global Flags

| Flag | Description |
|------|-------------|
| `-s, --service <name>` | Target specific service |
| `-e, --environment <name>` | Target specific environment |
| `--json` | Output as JSON |
| `-y, --yes` | Skip confirmation prompts |

## CI/CD Usage

```bash
# GitHub Actions example
- name: Deploy to Railway
  env:
    RAILWAY_TOKEN: ${{ secrets.RAILWAY_TOKEN }}
  run: |
    npm i -g @railway/cli
    railway up --detach
```

```bash
# Generic CI
export RAILWAY_TOKEN="project-token-here"
npm i -g @railway/cli
railway up --detach
```
