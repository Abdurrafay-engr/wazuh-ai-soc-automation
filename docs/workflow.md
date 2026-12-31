# Workflow configuration and validation

## Import the lab version

1. Download [wazuh-lab.json](../workflows/wazuh-lab.json) and import it into an isolated n8n workspace. Leave it inactive. Both exports use the same placeholder webhook path, so use one at a time.
2. Configure Header Auth, Groq, Gmail and Google Sheets credentials in n8n. Replace the invalid recipient and placeholder spreadsheet ID. Select the Alerts tab and confirm all six headers below.
3. Configure a separate error workflow if required. No error handler was linked in the submitted export.
4. Test with synthetic data only. The model receives the masked log and alert fields. Review redaction and provider approval before using live data.

Both copies omit credential bindings, webhook identifiers, instance metadata and pinned data. They use new node IDs, a replacement webhook path and disabled MCP access and execution progress saving. The lab also normalizes SrcIP whitespace and instructs the model to ignore embedded instructions. The sanitized original preserves the exported threshold and five-column mapping. Sticky notes were updated to match each copy.

## Lab nodes

| Node | Configuration |
| --- | --- |
| Webhook | Accept POST requests on the Wazuh alert route. Configure header authentication for X-Wazuh-Token using n8n credentials. Respond immediately on receipt. |
| Extract Alert | Read body.all_fields first and fall back to body. Extract timestamp, agent, rule, level, source IP and log. Mask sensitive log values before forwarding. |
| Severity Filter | Compare the numeric rule level with min_level, set to 5 in the lab version. Stop below the threshold. |
| SOC Analyst | Connect a Groq chat model. Treat event text as untrusted evidence. Keep tool access disabled and continue on model failure. |
| Gmail | Format the alert and analysis as HTML. Use the fallback message when no analysis is available. |
| Google Sheets | Append Time, Agent, Rule, Level, SrcIP and AI Summary in that order. |
| Error Workflow | Configure a separate administrator notification for failed executions. |

## Example review

A synthetic file integrity event reports a change to a monitored configuration file. The analyst can identify the change and its severity. The event alone cannot establish who authorized it. Compare the change with an approved maintenance record before taking action.

## Integration checks for a test environment

These are expected results to verify after importing the original workflow. Use synthetic alerts, a test mailbox and a separate spreadsheet.

| Test | Expected observation |
| --- | --- |
| Missing authentication header | Request rejected before processing |
| Level 4 | No model request, email or spreadsheet row |
| Level 5 | One email and one matching row |
| Synthetic password in the log | No password value reaches the model, email or sheet |
| Model unavailable | Email carries the fallback message and logging continues |
| Spreadsheet write fails | Administrator receives an error notification. Check for a previously sent email before replaying. |

Before using operational data, review provider access, log retention and redaction. Escape alert content in HTML and store untrusted spreadsheet fields as literal text. The offline example omits raw logs entirely.
