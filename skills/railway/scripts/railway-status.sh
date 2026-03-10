#!/usr/bin/env bash
# Check Railway project status: services, deployments, variables, domains.
#
# Usage:
#   ./railway-status.sh
#
# Requires: RAILWAY_API_TOKEN environment variable

set -euo pipefail

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

info()  { echo -e "${GREEN}[INFO]${NC} $*"; }
warn()  { echo -e "${YELLOW}[WARN]${NC} $*"; }
error() { echo -e "${RED}[ERROR]${NC} $*"; }
header() { echo -e "\n${CYAN}=== $* ===${NC}"; }

API_URL="https://backboard.railway.com/graphql/v2"

# Check for API token
if [[ -z "${RAILWAY_API_TOKEN:-}" ]]; then
  # Try CLI fallback
  if command -v railway &> /dev/null; then
    info "No RAILWAY_API_TOKEN set. Using CLI instead."
    echo ""
    railway status
    echo ""
    railway variable list 2>/dev/null || true
    exit 0
  fi
  error "RAILWAY_API_TOKEN not set. Export it or install the Railway CLI."
  exit 1
fi

# GraphQL helper
gql() {
  local query="$1"
  curl -s -X POST "$API_URL" \
    -H "Authorization: Bearer $RAILWAY_API_TOKEN" \
    -H "Content-Type: application/json" \
    -d "{\"query\": \"$query\"}"
}

# Check authentication
header "Authentication"
ME=$(gql "query { me { name email } }")
NAME=$(echo "$ME" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('data',{}).get('me',{}).get('name','unknown'))" 2>/dev/null || echo "unknown")
EMAIL=$(echo "$ME" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('data',{}).get('me',{}).get('email','unknown'))" 2>/dev/null || echo "unknown")
info "Logged in as: $NAME ($EMAIL)"

# List projects
header "Projects"
PROJECTS=$(gql "query { projects(first: 20) { edges { node { id name updatedAt } } } }")
echo "$PROJECTS" | python3 -c "
import sys, json
data = json.load(sys.stdin)
edges = data.get('data', {}).get('projects', {}).get('edges', [])
if not edges:
    print('  No projects found.')
else:
    for e in edges:
        n = e['node']
        print(f\"  - {n['name']} (ID: {n['id'][:12]}... updated: {n.get('updatedAt', 'N/A')[:10]})\")
" 2>/dev/null || echo "  Failed to parse projects."

# Rate limit info
header "Rate Limit"
RATE_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" -D - -X POST "$API_URL" \
  -H "Authorization: Bearer $RAILWAY_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query":"query { me { name } }"}' 2>/dev/null | grep -i "x-ratelimit" || echo "  Rate limit headers not available")
echo "$RATE_RESPONSE"

echo ""
info "Use 'railway status' (CLI) for detailed project info."
info "Use 'railway logs' to view deployment logs."
