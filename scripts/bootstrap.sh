#!/usr/bin/env bash
# Clona los repos de código de Lessoner dentro de ops-lessoner. Los que ya existen no se tocan.
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"

for repo in mic-lessoner spa-lessoner; do
  if [[ -d "$root/$repo/.git" ]]; then
    echo "$repo: ya existe"
  else
    gh repo clone "reinalx/$repo" "$root/$repo"
  fi
done
