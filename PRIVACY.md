# Privacy Policy

**Railway Deployer Plugin**
Last updated: March 10, 2026

## Data Collection

This plugin does **not** collect, store, transmit, or process any personal data, usage data, telemetry, analytics, or any other information from users. It operates entirely within the user's local environment.

## What This Plugin Does

This plugin provides instructional guidance, code examples, shell scripts, and best practices for deploying and managing applications on Railway. The plugin skill file itself does not:

- Store any user information locally or remotely
- Track usage, behavior, or analytics
- Collect any form of personally identifiable information (PII)

## Third-Party API Usage

**Important:** Some bundled scripts call external APIs when run by the user:

- **`railway-api.py`** calls the **Railway GraphQL API** (`https://backboard.railway.com/graphql/v2`) to manage projects, services, deployments, and variables. Running this script transmits your Railway API token and project data to Railway's servers.
- **`railway-status.sh`** calls the **Railway GraphQL API** when `RAILWAY_API_TOKEN` is set (makes multiple authenticated API requests to fetch user info and project list). If the token is not set, it falls back to the Railway CLI.
- **`railway-deploy.sh`** uses the **Railway CLI** (`railway` command), which communicates with Railway's servers to deploy your code.

Users are responsible for:
- Reviewing Railway's [privacy policy](https://railway.com/legal/privacy) and [terms of service](https://railway.com/legal/fair-use) before using the platform
- Managing their own API tokens securely (via environment variables, never hardcoded)
- Understanding that deployments transmit source code and Docker images to Railway's infrastructure

## Security

The bundled scripts authenticate using Railway API tokens provided by the user via environment variables. **No tokens or credentials are stored by this plugin.** Scripts access Railway's API to manage user-owned resources only.

## Disclaimer

THIS PLUGIN IS PROVIDED "AS IS" WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, AND NONINFRINGEMENT.

THE AUTHOR(S) SHALL NOT BE HELD LIABLE FOR ANY CLAIM, DAMAGES, LOSSES, DATA LOSS, OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT, OR OTHERWISE, ARISING FROM, OUT OF, OR IN CONNECTION WITH THE USE OF THIS PLUGIN OR ANY CODE, SCRIPTS, OR RECOMMENDATIONS IT PROVIDES.

ALL GUIDANCE, CODE EXAMPLES, AND RECOMMENDATIONS ARE FOR EDUCATIONAL AND DEVELOPMENT PURPOSES ONLY. USERS ARE SOLELY RESPONSIBLE FOR REVIEWING, TESTING, AND VALIDATING ALL GENERATED CODE BEFORE DEPLOYING TO PRODUCTION ENVIRONMENTS.

**USE AT YOUR OWN RISK.**

## Changes to This Policy

Any updates to this privacy policy will be reflected in this file and the "Last updated" date above.

## Contact

For questions about this privacy policy, open an issue at: https://github.com/asim266/railway-deployer/issues
