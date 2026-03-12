#!/usr/bin/env bash
# Deploy to Railway with pre-flight checks.
#
# Usage:
#   ./railway-deploy.sh                # Deploy current directory
#   ./railway-deploy.sh --detach       # Deploy without log streaming
#   ./railway-deploy.sh --service api  # Deploy specific service

set -euo pipefail

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

info()  { echo -e "${GREEN}[INFO]${NC} $*"; }
warn()  { echo -e "${YELLOW}[WARN]${NC} $*"; }
error() { echo -e "${RED}[ERROR]${NC} $*"; }

# Parse arguments into array for safe expansion
DEPLOY_FLAGS=()
DETACH=""
while [[ $# -gt 0 ]]; do
  case $1 in
    --detach) DETACH="true"; DEPLOY_FLAGS+=("--detach"); shift ;;
    --service) DEPLOY_FLAGS+=("-s" "$2"); shift 2 ;;
    *) error "Unknown argument: $1"; exit 1 ;;
  esac
done

# Check CLI is installed
if ! command -v railway &> /dev/null; then
  error "Railway CLI not found. Install with: brew install railway"
  exit 1
fi

# Check authentication
if ! railway whoami &> /dev/null 2>&1; then
  error "Not authenticated. Run: railway login"
  exit 1
fi

info "Authenticated as: $(railway whoami 2>/dev/null || echo 'unknown')"

# Check project is linked
if ! railway status &> /dev/null 2>&1; then
  error "No project linked. Run: railway link"
  exit 1
fi

info "Project status:"
railway status

# Check for railway.toml or railway.json
if [[ -f "railway.toml" ]]; then
  info "Found railway.toml configuration"
elif [[ -f "railway.json" ]]; then
  info "Found railway.json configuration"
else
  warn "No railway.toml or railway.json found. Using dashboard settings."
fi

# Check for Dockerfile
if [[ -f "Dockerfile" ]]; then
  info "Dockerfile detected"
fi

# Pre-flight checks
echo ""
info "=== Pre-flight Checks ==="

# Check for .env files that shouldn't be deployed
if [[ -f ".env" ]]; then
  warn ".env file exists. Ensure secrets are set as Railway variables, not in .env"
fi

# Check .gitignore
if [[ -f ".gitignore" ]]; then
  if ! grep -q "node_modules" .gitignore 2>/dev/null && [[ -d "node_modules" ]]; then
    warn "node_modules/ not in .gitignore — may slow upload"
  fi
fi

# Check for common issues
if [[ -f "package.json" ]]; then
  # Check if start script exists
  if ! grep -q '"start"' package.json 2>/dev/null; then
    warn "No 'start' script in package.json. Ensure startCommand is set in railway.toml"
  fi
  # Check for PORT usage
  if ! grep -rq "process.env.PORT\|PORT\|port" src/ 2>/dev/null && \
     ! grep -rq "process.env.PORT\|PORT\|port" index.* 2>/dev/null; then
    warn "Could not verify PORT env var usage. Ensure your app listens on process.env.PORT"
  fi
fi

if [[ -f "requirements.txt" ]] || [[ -f "pyproject.toml" ]]; then
  info "Python project detected"
fi

echo ""
info "=== Deploying ==="

# Deploy
railway up "${DEPLOY_FLAGS[@]}"

if [[ -z "$DETACH" ]]; then
  info "Deployment complete."
else
  info "Deployment started (detached). Check status with: railway logs"
fi
