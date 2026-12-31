# Wazuh AI SOC Automation

**Abdur Rafay · Security operations and workflow automation**

I used n8n to route Wazuh alerts to an analyst. The workflow filters low-severity events before calling an AI model, then emails the alert and records it in Google Sheets. If the model fails, the analyst still receives the alert.

## Choose a workflow

| Inactive n8n export | Minimum level | Google Sheets |
| --- | ---: | --- |
| [Lab version](workflows/wazuh-lab.json) | 5 | Five alert fields plus AI Summary |
| [Sanitized original](workflows/wazuh-sanitized.json) | 20 | Time, Agent, Rule, Level, SrcIP |

The source notes specified level 5, but the exported node used 20. An event at level 5 stops in the original. The diagram and [offline demo](demo.py) illustrate the lab version. [Configure a test environment](docs/workflow.md) before running it.

![n8n editor showing the Wazuh alert pipeline and Groq model](docs/workflow.webp)

*Original editor view. Warning icons are visible. This screenshot shows the node layout and does not verify a successful run.*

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
- **Keep a fallback.** The email includes “AI analysis unavailable” if analysis fails. Configure a separate error workflow to handle notification and logging errors.

## Try the offline example

Run `python3 demo.py` with Python 3.9 or later. The script checks the level 4/5 boundary, nested and direct alert formats, missing levels, field selection and a simulated AI failure. It prints the expected routing decisions and a synthetic sheet row. No accounts or tokens are needed.

[Workflow configuration and validation checklist](docs/workflow.md)
