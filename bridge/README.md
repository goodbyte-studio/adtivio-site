# Private enquiry bridge (not deployed)

The three-step website brief is a local fictional-data preview until an authorized Apps Script web app has been configured and verified. No form data is stored in the browser, emailed, sent to any CRM, or shared with a dashboard. The only future destination is the owner's private Enquiries spreadsheet.

## Deployment gate

- Read the official [Apps Script web app deployment guide](https://developers.google.com/apps-script/guides/web), [service quotas](https://developers.google.com/apps-script/guides/services/quotas), and [Google lock service](https://developers.google.com/apps-script/reference/lock). Confirm the actual account supports anonymous access, its quota and permissions; no paid plan or unrestricted account changes.
- In an owner-controlled Apps Script project, install Code.gs. Set script property ENQUIRY_SHEET_ID to the previously approved private spreadsheet ID, not in this repository. Confirm the spreadsheet remains private and exact 25-column Enquiries schema matches. Leave ENQUIRIES_ENABLED unset by default.
- Confirm least-privilege permissions; script uses spreadsheet read/write only for the configured target and needs no email, Drive sharing, third-party calls, dashboard, or access tokens in frontend. Review execution-as-deployer and anonymous access implications. Public web endpoint can be abused; the 20-per-hour cache cap and honeypot are best-effort, not robust bot authentication. Add an authorized anti-abuse measure before broad public rollout if needed; fail closed if not supportable.
- Use a separate owner-controlled synthetic test sheet of the same schema first, validate disabled mode, malformed fields, duplicate handling, formula injection and concurrency. Make a genuine browser POST with synthetic values only, read back expected row, then remove synthetic test data. Confirm private sheet sharing untouched, no external calls or email, and failure results don't falsely claim success.
- Switch private config to the exact approved sheet only after tests, verify access and privacy, set ENQUIRIES_ENABLED=yes, and enter the verified execute URL in docs/brief.js. Never include the spreadsheet ID, private data, credentials, or real test submissions in GitHub. A deployed anonymous endpoint is public, not a secret. Disable immediately by clearing ENQUIRIES_ENABLED or removing endpoint if abused. The client posts only to the explicitly configured HTTPS endpoint. Consent and optional follow-up are separate; no follow-up automation.
- Do not deploy if anonymous access is unsupported, permissions would be excessive, or full live synthetic testing cannot be completed. The currently shipped preview must remain no-send.

## Local tests
`node tests/bridge.test.cjs` runs mock service tests without calling Google. Browser CI exercises all three steps, preserves input while navigating, rejects missing consent and confirms preview does not send or persist anything at four viewport widths.
