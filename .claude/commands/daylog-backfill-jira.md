Backfill Jira ticket activity into daylog for the last N days (default 7 — check if the user specified a different number).

Steps:

1. Find the user's Jira account: use the Atlassian MCP connector's `atlassianUserInfo` (or `lookupJiraAccountId`) to resolve the current account ID if it isn't already known.
2. Query for issues the user transitioned, commented on, or logged work on in the last N days. Jira Cloud JQL has no `commentedBy` operator (that is a ScriptRunner function), so widen on involvement instead — commenting auto-adds the user as a watcher unless Autowatch is off. Use `searchJiraIssuesUsingJql` with:
   ```
   (assignee = currentUser() OR reporter = currentUser()
    OR watcher = currentUser() OR worklogAuthor = currentUser())
   AND updated >= -Nd ORDER BY updated DESC
   ```
3. That query intentionally returns issues **other people** touched too, so only emit an object where *this user* did something in the window. Per issue:
   - a status transition **by this user** → one object, using that changelog entry's own timestamp and `"action": "transitioned to <status>"`
   - otherwise a comment **by this user** → one object, using the comment's `created` time and `"action": "commented"`
   - otherwise skip the issue. Do not fall back to the issue's `updated` timestamp on this query — that would log tickets somebody else touched while the user merely watches them.
   ```json
   {
     "key": "AXON-1234",
     "summary": "Fixed partition pruning bug",
     "transitioned_at": "2026-07-08T14:00:00Z",
     "action": "transitioned to Done"
   }
   ```
   Use the issue summary for `summary`. Prefer the real changelog/comment timestamp over the issue's `updated` field — `updated` reflects whatever happened last, which is often not the thing the user did.
4. Collect all objects into a JSON array and pipe it into:
   ```
   dl import-events --source jira
   ```
   (via the Bash tool, writing the JSON to stdin — e.g. `echo '<json>' | dl import-events --source jira`, or write it to a temp file and use `--file`).
5. Python (not you) applies the rules: default 60-minute duration, `needs_review: true` flag, and idempotency — re-running this command for a ticket/day already imported is a no-op. You do not need to check for duplicates yourself.
6. Report back to the user how many entries were imported, and remind them the durations are placeholders (`~` marker in `dl day`) editable via `dl edit <entry-id> -d <minutes>`.

Only use facts returned by the MCP calls. Don't guess at ticket content or fabricate timestamps for issues the query didn't return.
