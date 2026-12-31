# Wazuh AI SOC Automation

**Abdur Rafay · Security operations and workflow automation**

I used n8n to route Wazuh alerts to an analyst. The workflow filters low-severity events before calling an AI model, then emails the alert and records it in Google Sheets. If the model fails, the analyst still receives the alert.

This repository documents the original workflow and includes a [standalone Python demo](demo.py) with synthetic data. The original n8n export is pending. The demo makes no network requests.

## Alert path

```mermaid
flowchart TD
    A[Wazuh POST] --> B[Authenticated n8n webhook]
    B --> C[Extract fields and mask secrets]
    C --> D{Level at least 5?}
    D -->|No| E[Stop]
    D -->|Yes| F[Read-only analysis via Groq]
    F -->|Success| G[Gmail alert]
    F -->|Failure| H[Mark analysis unavailable]
    H --> G
    G --> I[Append Google Sheets row]
    G -.->|Failure| J[Notify administrator]
    I -.->|Failure| J
```

## Design decisions

- **Acknowledge early.** HTTP 200 confirms webhook receipt. Check the n8n execution, inbox and sheet separately to verify delivery.
- **Limit AI authority.** The analyst node has no execution tools. It returns a summary, risk, evidence, potential impact and recommended action. A human decides whether to respond.
- **Keep a fallback.** The email includes “AI analysis unavailable” if analysis fails. A separate error workflow handles notification and logging errors.

## Try the offline example

Run `python3 demo.py` with Python 3.9 or later. The script checks the level 4/5 boundary, nested and direct alert formats, missing levels, field selection and a simulated AI failure. It prints the expected routing decisions and a synthetic sheet row. No accounts or tokens are needed.

[Workflow configuration and validation checklist](docs/workflow.md)
