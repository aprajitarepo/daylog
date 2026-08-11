#!/usr/bin/env bash
#
# Deterministic Jira -> daylog sync, as an alternative to the headless
# `claude -p` + Atlassian MCP path used by `dl checkpoint`.
#
# It emits exactly the JSON `dl import-events --source jira` already expects,
# so Python still applies every rule (duration, dedup, needs_review,
# done-status tagging). This script only supplies raw facts.
#
#   ./scripts/jira-sync.sh setup     # store site/email/token (Keychain)
#   ./scripts/jira-sync.sh check     # verify auth works
#   ./scripts/jira-sync.sh fetch     # print the JSON, import nothing
#   ./scripts/jira-sync.sh sync      # fetch | dl import-events --source jira
#
# Optional: DAYS=3 ./scripts/jira-sync.sh sync   (default: today only)
#
# Requires: curl, jq. Token: id.atlassian.com/manage-profile/security/api-tokens

set -euo pipefail

SERVICE="daylog-jira"
CONF="${DAYLOG_HOME:-$HOME/.daylog}/jira.conf"
DAYS="${DAYS:-0}"

die() { printf '%s\n' "$*" >&2; exit 1; }

need() {
  command -v "$1" >/dev/null 2>&1 || die "missing dependency: $1"
}

load_conf() {
  [ -f "$CONF" ] || die "not configured — run: $0 setup"
  # shellcheck disable=SC1090
  . "$CONF"
  # JIRA_SITES is space-separated. An Atlassian API token is account-level,
  # not site-scoped, so one token authenticates every site the account can
  # reach -- which is why multi-site is a loop here and a permissions mess in
  # the MCP path. JIRA_SITE (singular) still works, from older configs.
  : "${JIRA_EMAIL:?JIRA_EMAIL missing from $CONF}"
  JIRA_SITES="${JIRA_SITES:-${JIRA_SITE:-}}"
  [ -n "$JIRA_SITES" ] || die "no JIRA_SITES in $CONF — run: $0 setup"

  if [ -n "${DAYLOG_JIRA_TOKEN:-}" ]; then
    TOKEN="$DAYLOG_JIRA_TOKEN"                     # env wins, for CI/Linux
  elif command -v security >/dev/null 2>&1; then
    TOKEN="$(security find-generic-password -s "$SERVICE" -a "$JIRA_EMAIL" -w 2>/dev/null || true)"
  fi
  [ -n "${TOKEN:-}" ] || die "no token found — run: $0 setup (or set DAYLOG_JIRA_TOKEN)"
}

api() {
  # $1 = site base URL, $2 = path (with leading slash), rest = extra curl args
  local site="$1" path="$2"; shift 2
  curl -sS --fail-with-body --max-time 30 \
    -u "$JIRA_EMAIL:$TOKEN" \
    -H "Accept: application/json" \
    "$site$path" "$@"
}

cmd_setup() {
  need curl
  local sites email token
  echo "Jira site URLs, space-separated if you have more than one."
  echo "  e.g. https://acme.atlassian.net https://acme-eng.atlassian.net"
  read -r -p "Sites: " sites
  read -r -p "Atlassian account email: " email
  # -s: never echo the token, and never let it reach the shell history
  read -r -s -p "API token (input hidden): " token; echo

  local cleaned=""
  for s in $sites; do cleaned="$cleaned ${s%/}"; done
  cleaned="${cleaned# }"
  [ -n "$cleaned" ] && [ -n "$email" ] && [ -n "$token" ] || die "all three values are required"

  mkdir -p "$(dirname "$CONF")"
  printf 'JIRA_SITES="%s"\nJIRA_EMAIL=%s\n' "$cleaned" "$email" > "$CONF"
  chmod 600 "$CONF"

  if command -v security >/dev/null 2>&1; then
    security add-generic-password -U -s "$SERVICE" -a "$email" -w "$token" \
      && echo "token stored in Keychain (service: $SERVICE)"
  else
    echo "no macOS Keychain here — export it instead, ideally from your own secret store:"
    echo "  export DAYLOG_JIRA_TOKEN='<token>'"
  fi

  echo "site/email written to $CONF (no secret in that file)"
  cmd_check
}

cmd_check() {
  need curl; need jq
  load_conf
  local failed=0 site me
  for site in $JIRA_SITES; do
    if me="$(api "$site" "/rest/api/3/myself" 2>/dev/null)"; then
      printf '  ok   %s — %s (%s)\n' "$site" \
        "$(printf '%s' "$me" | jq -r '.displayName')" \
        "$(printf '%s' "$me" | jq -r '.accountId')"
    else
      printf '  FAIL %s — auth failed or no access\n' "$site"
      failed=1
    fi
  done
  # Loud on purpose: a site you cannot reach must not look like a quiet day.
  [ "$failed" -eq 0 ] || die "one or more sites unreachable"
}

# Issues the current user touched in the window, with changelog so real status
# transitions can be preferred over a bare "updated" timestamp.
cmd_fetch() {
  need curl; need jq
  load_conf

  local account_id since jql payload site
  # One account, so accountId is resolved once and reused for every site.
  for site in $JIRA_SITES; do
    account_id="$(api "$site" "/rest/api/3/myself" 2>/dev/null | jq -r '.accountId')" && break
  done
  [ -n "${account_id:-}" ] && [ "$account_id" != "null" ] || die "could not resolve accountId on any site"

  if [ "$DAYS" -le 0 ]; then
    since="startOfDay()"
  else
    since="-${DAYS}d"
  fi

  # Jira Cloud JQL has no `commentedBy` (that is a ScriptRunner function), so
  # widen on involvement instead and detect this user's comments from the
  # returned comment data below. Commenting auto-adds you as a watcher unless
  # you turned off "Autowatch", which is what makes `watcher` do the work here.
  jql="(assignee = currentUser() OR reporter = currentUser() OR watcher = currentUser()"
  jql="$jql OR worklogAuthor = currentUser()) AND updated >= $since ORDER BY updated DESC"

  payload="$(jq -n --arg jql "$jql" '{
    jql: $jql,
    maxResults: 100,
    fields: ["summary", "updated", "comment"],
    expand: ["changelog"]
  }')"

  # Query every configured site and concatenate. A site that errors is
  # reported on stderr rather than silently contributing nothing -- the exact
  # failure that hid a whole Atlassian site from the MCP path.
  local raw all="[]" reachable=0
  for site in $JIRA_SITES; do
    # /rest/api/3/search/jql is the current endpoint; older sites still serve
    # /rest/api/3/search, so fall back rather than failing outright.
    raw="$(api "$site" "/rest/api/3/search/jql" -X POST -H "Content-Type: application/json" -d "$payload" 2>/dev/null || true)"
    if [ -z "$raw" ] || ! printf '%s' "$raw" | jq -e '.issues' >/dev/null 2>&1; then
      raw="$(api "$site" "/rest/api/3/search" -X POST -H "Content-Type: application/json" -d "$payload" 2>/dev/null || true)"
    fi
    if [ -z "$raw" ] || ! printf '%s' "$raw" | jq -e '.issues' >/dev/null 2>&1; then
      printf 'warning: %s unreachable or returned no issue list\n' "$site" >&2
      continue
    fi
    reachable=$((reachable + 1))
    all="$(jq -n --argjson a "$all" --argjson b "$(printf '%s' "$raw" | jq '.issues')" '$a + $b')"
  done
  [ "$reachable" -gt 0 ] || die "no configured Jira site was reachable"

  raw="$(jq -n --argjson issues "$all" '{issues: $issues}')"

  # Only *this user's* actions become entries: status transitions first (they
  # carry the wording daylog keyword-matches to tag jira-status:done), then
  # comments. import_jira_events dedups per key-per-day and keeps the first
  # match, so transitions deliberately precede comments.
  #
  # There is no bare "issue was updated" fallback by default: with the widened
  # JQL above that would log tickets somebody *else* touched while you merely
  # watch them. INCLUDE_ASSIGNED=1 brings it back for assigned issues only.
  printf '%s' "$raw" | jq \
    --arg me "$account_id" \
    --argjson days "$DAYS" \
    --argjson include_assigned "${INCLUDE_ASSIGNED:-0}" '
    def cutoff:
      (now - ($days * 86400)) | todate | .[0:10];
    [ .issues[]?
      | . as $i
      | [ $i.changelog.histories[]?
          | select(.author.accountId == $me)
          | select(.created[0:10] >= cutoff)
          | . as $h
          | $h.items[]?
          | select(.field == "status")
          | { key: $i.key,
              transitioned_at: $h.created,
              action: ("Moved to " + (.toString // "unknown")),
              summary: $i.fields.summary }
        ] as $transitions
      | [ $i.fields.comment.comments[]?
          | select(.author.accountId == $me)
          | select(.created[0:10] >= cutoff)
          | { key: $i.key,
              timestamp: .created,
              action: "Commented",
              summary: $i.fields.summary }
        ] as $comments
      | if ($transitions | length) > 0 then $transitions[]
        elif ($comments | length) > 0 then $comments[]
        elif $include_assigned == 1 then
          { key: $i.key,
            timestamp: $i.fields.updated,
            action: null,
            summary: $i.fields.summary }
        else empty
        end
    ]'
}

cmd_sync() {
  command -v dl >/dev/null 2>&1 || die "dl not on PATH"
  local events count
  events="$(cmd_fetch)"
  count="$(printf '%s' "$events" | jq 'length')"
  if [ "$count" -eq 0 ]; then
    echo "no Jira activity in window"
    return 0
  fi
  printf '%s' "$events" | dl import-events --source jira
}

case "${1:-}" in
  setup) cmd_setup ;;
  check) cmd_check ;;
  fetch) cmd_fetch ;;
  sync)  cmd_sync ;;
  *) die "usage: $0 {setup|check|fetch|sync}   (DAYS=n for a wider window)" ;;
esac
