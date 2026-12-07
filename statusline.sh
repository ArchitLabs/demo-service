#!/bin/bash
# A status line for Claude Code: the model, how much of the context window is used,
# the session's estimated cost and the git branch.
# Claude Code sends the session as JSON on stdin and shows what this prints.
input=$(cat)

MODEL=$(echo "$input" | jq -r '.model.display_name // "?"')
PCT=$(echo "$input" | jq -r '.context_window.used_percentage // 0' | cut -d. -f1)
COST=$(echo "$input" | jq -r '.cost.total_cost_usd // 0')
DIR=$(echo "$input" | jq -r '.workspace.current_dir // "."')
BRANCH=$(git -C "$DIR" branch --show-current 2>/dev/null)

printf '[%s] %s%% context | $%.2f | git:%s\n' "$MODEL" "$PCT" "$COST" "${BRANCH:--}"
