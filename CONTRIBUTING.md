# Contributing

Small changes are welcome. Describe the workflow you are improving, your OS, and how another person can reproduce the behavior. For UI changes, include a screenshot made with sample data.

## Design rules

- The only capture paths start with a local human action. Keep capture, preview and submission separate.
- New connections must identify their destination and keep credentials out of logs. Keep images out of chat history and isolate text context by provider.
- Render responses as inert text. Provider output cannot control the desktop.
- Keep MCP calls local to stdio. Require a fresh user submission for each outgoing message and match the pending ID before displaying an answer.

## Useful first contributions

An accessible keyboard selection mode, native Wayland portal support and macOS shortcut support would all help. Open an issue with your proposed interaction before larger changes.

For privacy vulnerabilities, use GitHub private reporting if enabled or contact the maintainer privately. Never include credentials, real customer data or an unredacted desktop in an issue.
