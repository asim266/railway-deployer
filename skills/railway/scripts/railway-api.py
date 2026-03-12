#!/usr/bin/env python3
"""Railway GraphQL API client for common operations.

Usage:
    python railway-api.py whoami
    python railway-api.py projects
    python railway-api.py deploy <project-id> <service-id> <env-id> --image nginx:latest
    python railway-api.py logs <deployment-id>
    python railway-api.py vars <project-id> <env-id> [--service <service-id>]
    python railway-api.py set-var <project-id> <env-id> <service-id> <KEY> <VALUE>
    python railway-api.py redeploy <deployment-id>
    python railway-api.py rollback <deployment-id>
    python railway-api.py stop <deployment-id>

Requires: RAILWAY_API_TOKEN environment variable
"""

import argparse
import json
import os
import sys
import urllib.request
import urllib.error

API_URL = "https://backboard.railway.com/graphql/v2"


def get_token():
    token = os.environ.get("RAILWAY_API_TOKEN")
    if not token:
        print("Error: RAILWAY_API_TOKEN environment variable not set.")
        print("Create one at: https://railway.com/account/tokens")
        sys.exit(1)
    return token


def gql(query, variables=None):
    token = get_token()
    payload = {"query": query}
    if variables:
        payload["variables"] = variables

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        API_URL,
        data=data,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
    )

    try:
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        # Truncate error body to avoid leaking sensitive info
        print(f"API error ({e.code}): {body[:200]}")
        sys.exit(1)

    if "errors" in result:
        for err in result["errors"]:
            print(f"GraphQL error: {err.get('message', err)}")
        sys.exit(1)

    return result["data"]


def cmd_whoami(_args):
    data = gql("query { me { name email id } }")
    me = data["me"]
    print(f"Name:  {me['name']}")
    print(f"Email: {me['email']}")
    print(f"ID:    {me['id']}")


def cmd_projects(_args):
    data = gql("""
        query {
            projects(first: 50) {
                edges {
                    node { id name description updatedAt }
                }
            }
        }
    """)
    edges = data["projects"]["edges"]
    if not edges:
        print("No projects found.")
        return

    print(f"{'Name':<30} {'ID':<30} {'Updated':<12}")
    print("-" * 72)
    for e in edges:
        n = e["node"]
        updated = (n.get("updatedAt") or "")[:10]
        print(f"{n['name']:<30} {n['id']:<30} {updated:<12}")


def cmd_deploy(args):
    source = {}
    if args.image:
        source["image"] = args.image
    elif args.repo:
        # Use githubRepoDeploy for repo-based deploys
        data = gql("""
            mutation($input: githubRepoDeployInput!) {
                githubRepoDeploy(input: $input)
            }
        """, {
            "input": {
                "projectId": args.project_id,
                "serviceId": args.service_id,
                "environmentId": args.env_id,
                "repo": {
                    "fullRepoName": args.repo,
                    "branch": args.branch or "main",
                },
            }
        })
        print("GitHub deploy triggered.")
        return
    else:
        print("Error: specify --image or --repo")
        sys.exit(1)

    data = gql("""
        mutation($input: ServiceDeployInput!) {
            serviceDeploy(input: $input)
        }
    """, {
        "input": {
            "projectId": args.project_id,
            "serviceId": args.service_id,
            "environmentId": args.env_id,
            "source": source,
        }
    })
    print("Deploy triggered successfully.")


def cmd_logs(args):
    data = gql("""
        query($id: String!, $limit: Int) {
            deploymentLogs(deploymentId: $id, limit: $limit) {
                ... on Log {
                    message
                    timestamp
                    severity
                }
            }
        }
    """, {"id": args.deployment_id, "limit": args.limit})

    logs = data.get("deploymentLogs", [])
    if not logs:
        print("No logs found.")
        return

    for log in logs:
        ts = (log.get("timestamp") or "")[:19]
        sev = log.get("severity", "")
        msg = log.get("message", "")
        print(f"[{ts}] [{sev}] {msg}")


def cmd_vars(args):
    variables = {"projectId": args.project_id, "environmentId": args.env_id}
    if args.service:
        variables["serviceId"] = args.service

    # Static query with optional serviceId — avoids dynamic query construction
    query = """
        query($projectId: String!, $environmentId: String!, $serviceId: String) {
            variables(projectId: $projectId, environmentId: $environmentId, serviceId: $serviceId)
        }
    """
    data = gql(query, variables)
    vars_data = data.get("variables", {})
    if not vars_data:
        print("No variables found.")
        return

    SENSITIVE = {"key", "token", "secret", "password", "pass", "auth", "credential", "url"}
    for key, value in sorted(vars_data.items()):
        k = key.lower()
        if any(s in k for s in SENSITIVE):
            display = "*" * min(len(value), 12)
        else:
            display = value
        print(f"  {key}={display}")


def cmd_set_var(args):
    gql("""
        mutation($input: VariableUpsertInput!) {
            variableUpsert(input: $input)
        }
    """, {
        "input": {
            "projectId": args.project_id,
            "environmentId": args.env_id,
            "serviceId": args.service_id,
            "name": args.key,
            "value": args.value,
        }
    })
    print(f"Variable {args.key} set successfully.")


def cmd_redeploy(args):
    gql("mutation($id: String!) { deploymentRedeploy(id: $id) { id status } }",
        {"id": args.deployment_id})
    print("Redeploy triggered.")


def cmd_rollback(args):
    gql("mutation($id: String!) { deploymentRollback(id: $id) { id status } }",
        {"id": args.deployment_id})
    print("Rollback triggered.")


def cmd_stop(args):
    gql("mutation($id: String!) { deploymentStop(id: $id) }",
        {"id": args.deployment_id})
    print("Deployment stopped.")


def main():
    parser = argparse.ArgumentParser(description="Railway GraphQL API client")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("whoami", help="Show current user")
    sub.add_parser("projects", help="List projects")

    deploy_p = sub.add_parser("deploy", help="Deploy a service")
    deploy_p.add_argument("project_id")
    deploy_p.add_argument("service_id")
    deploy_p.add_argument("env_id")
    deploy_p.add_argument("--image", help="Docker image to deploy")
    deploy_p.add_argument("--repo", help="GitHub repo (user/repo)")
    deploy_p.add_argument("--branch", default="main", help="Branch (default: main)")

    logs_p = sub.add_parser("logs", help="View deployment logs")
    logs_p.add_argument("deployment_id")
    logs_p.add_argument("--limit", type=int, default=100)

    vars_p = sub.add_parser("vars", help="List variables")
    vars_p.add_argument("project_id")
    vars_p.add_argument("env_id")
    vars_p.add_argument("--service", help="Service ID")

    setvar_p = sub.add_parser("set-var", help="Set a variable")
    setvar_p.add_argument("project_id")
    setvar_p.add_argument("env_id")
    setvar_p.add_argument("service_id")
    setvar_p.add_argument("key")
    setvar_p.add_argument("value")

    redeploy_p = sub.add_parser("redeploy", help="Redeploy")
    redeploy_p.add_argument("deployment_id")

    rollback_p = sub.add_parser("rollback", help="Rollback deployment")
    rollback_p.add_argument("deployment_id")

    stop_p = sub.add_parser("stop", help="Stop deployment")
    stop_p.add_argument("deployment_id")

    args = parser.parse_args()

    commands = {
        "whoami": cmd_whoami,
        "projects": cmd_projects,
        "deploy": cmd_deploy,
        "logs": cmd_logs,
        "vars": cmd_vars,
        "set-var": cmd_set_var,
        "redeploy": cmd_redeploy,
        "rollback": cmd_rollback,
        "stop": cmd_stop,
    }
    commands[args.command](args)


if __name__ == "__main__":
    main()
