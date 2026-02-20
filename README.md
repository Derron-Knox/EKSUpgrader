# EKS Upgrade Watcher 🛰️

A lightweight automation tool to detect new Amazon EKS versions and kick off the upgrade planning process "soup to nuts."

## The Problem
EKS upgrades are a recurring lifecycle event, yet they often feel like a "fire drill." Planning is usually manual, checklists are scattered, and because different engineers handle the task each time, the documentation and risk assessment aren't consistent.

## The Solution
This tool monitors the EKS API for new `AVAILABLE` versions. When a new release drops, it:

1. **Checks State:** Consults DynamoDB to see if we've already handled this version.
2. **Scans for Risks:** Runs AWS Native Insights and the `eksup` utility to find API deprecations or cluster-specific issues.
3. **Creates Artifacts:**
   * Generates a **Wiki Page** (GitLab/Confluence/etc.) to serve as the permanent technical record for that version.
4. **Announces the Release:** Sends an automated email to the team with links to the Wiki page. Slack notifications can also be enabled as an optional secondary alert to keep channel noise down.

## Project Structure
```text
.
├── Dockerfile               # Multi-stage production image
├── serverless.yml           # IaC for Lambda, EventBridge, and DynamoDB
├── src/
│   ├── handler.py           # Core logic loop (Secrets Manager + EKS + Artifacts)
├── requirements.txt         # Python dependencies
└── README.md                # This file
```

## Deployment
```bash
docker build -t eks-upgrade-watcher .
serverless deploy --stage prod
```