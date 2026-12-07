#!/usr/bin/env bash
# Copies every KEY=VALUE from a .env file into Automic Vault. The .env file is left untouched.
# Usage: import-env.sh FILE [PROJECT_DIR]   (no PROJECT_DIR = save as Global Values)
# Each save asks for your Approval in the Automic Vault app. Values are never printed.
set -euo pipefail

file="${1:?usage: import-env.sh FILE [PROJECT_DIR]}"
project_dir="${2:-}"
[ -f "$file" ] || { echo "No such file: $file" >&2; exit 1; }
command -v av >/dev/null || { echo "av not found: install and open Automic Vault first" >&2; exit 1; }

save_args=(--stdin)
[ -n "$project_dir" ] && save_args+=(--project-directory="$project_dir")

while IFS= read -r line || [ -n "$line" ]; do
	[[ "$line" =~ ^[[:space:]]*(#|$) ]] && continue
	line="${line#export }"
	if [[ ! "$line" =~ ^([A-Za-z_][A-Za-z0-9_]*)=(.*)$ ]]; then
		echo "Unparseable line in $file (not KEY=VALUE): ${line%%=*}=…" >&2
		exit 1
	fi
	name="${BASH_REMATCH[1]}"
	value="${BASH_REMATCH[2]}"
	# Strip one pair of matching surrounding quotes.
	if [[ "$value" =~ ^\"(.*)\"$ || "$value" =~ ^\'(.*)\'$ ]]; then
		value="${BASH_REMATCH[1]}"
	fi
	if [ -z "$value" ]; then
		echo "skip  $name (empty value)"
		continue
	fi
	echo "save  $name${project_dir:+  [project: $project_dir]}"
	printf '%s' "$value" | av save "${save_args[@]}" "$name"
done <"$file"
