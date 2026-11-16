#!/usr/bin/env bash
# Publish Masar to Cloudflare Pages (project "masar", live at https://masar-a8o.pages.dev).
# Stages only the shipping files, so README, the icon tool and .git never go out.
# Remember to bump CACHE in sw.js first, or returning players keep the old build.
set -euo pipefail
cd "$(dirname "$0")"
# checkpoint: refuse to publish if a new game could repeat a question (set -e stops here on failure)
node check-questions.js
OUT="$(mktemp -d)"
cp -r index.html questions.js sw.js manifest.json privacy.html icon-192.png icon-512.png audio .well-known "$OUT"/
npx -y wrangler@latest pages deploy "$OUT" --project-name masar --branch main --commit-dirty=true
rm -rf "$OUT"
