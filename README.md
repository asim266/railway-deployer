# Railway Deployer - Claude Code Skill Plugin

Expert Railway deployment guidance covering the GraphQL API, CLI workflows, service management, databases, networking, volumes, and production best practices.

## What This Skill Does

This skill helps Claude Code users deploy and manage applications on Railway. It provides:

- **Complete deployment workflows** — from project setup to production
- **GraphQL API reference** — 172 queries + 95 mutations with working examples
- **CLI command reference** — every Railway CLI command documented
- **Config as code** — railway.toml/json configuration with environment overrides
- **Database management** — PostgreSQL, MySQL, Redis, MongoDB setup and best practices
- **Networking patterns** — public domains, private networking, TCP proxies
- **Production checklist** — health checks, restart policies, security, backups
- **Helper scripts** — pre-flight deploy checker, API client, status dashboard

## Installation

Add this plugin to your Claude Code configuration:

```bash
claude plugin add asim266/railway-deployer
```

Or clone and add locally:
```bash
git clone https://github.com/asim266/railway-deployer.git
```

## Bundled Scripts

| Script | Description |
|--------|-------------|
| `scripts/railway-deploy.sh` | Pre-flight checks + deploy via CLI |
| `scripts/railway-status.sh` | Project status dashboard (CLI or API) |
| `scripts/railway-api.py` | Python GraphQL API client for common operations |

### railway-api.py Usage

```bash
export RAILWAY_API_TOKEN="your-token"

python railway-api.py whoami
python railway-api.py projects
python railway-api.py deploy <project-id> <service-id> <env-id> --image nginx:latest
python railway-api.py logs <deployment-id>
python railway-api.py vars <project-id> <env-id> --service <service-id>
python railway-api.py set-var <project-id> <env-id> <service-id> KEY value
python railway-api.py redeploy <deployment-id>
python railway-api.py rollback <deployment-id>
python railway-api.py stop <deployment-id>
```

## Skill Structure

```
railway-deployer/
├── .claude-plugin/
│   └── plugin.json
├── skills/
│   └── railway/
│       ├── SKILL.md                          # Main skill file
│       ├── references/
│       │   ├── graphql-api-guide.md          # Complete API reference
│       │   ├── cli-guide.md                  # CLI command reference
│       │   ├── config-guide.md               # railway.toml/json config
│       │   ├── networking-guide.md           # Domains, private networking
│       │   └── databases-guide.md            # Database setup & management
│       └── scripts/
│           ├── railway-deploy.sh             # Deploy with pre-flight checks
│           ├── railway-status.sh             # Status dashboard
│           └── railway-api.py                # Python API client
├── README.md
├── LICENSE
├── PRIVACY.md
└── CHANGELOG.md
```

## License

MIT License — see [LICENSE](LICENSE) for details.
