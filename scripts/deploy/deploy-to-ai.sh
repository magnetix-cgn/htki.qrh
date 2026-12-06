#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$repo_root"
if [[ "$#" -gt 1 || ( "$#" -eq 1 && "$1" != "--rules-only" ) ]]; then
  echo "Usage: $0 [--rules-only]" >&2
  exit 1
fi
case "$(git remote get-url origin)" in
  https://github.com/magnetix-cgn/htki.qrh.git|https://github.com/magnetix-cgn/htki.qrh|git@github.com:magnetix-cgn/htki.qrh.git) ;;
  *) echo "[deploy] expected the dedicated HTKI QRH repository" >&2; exit 1 ;;
esac
if [[ -n "$(git status --porcelain)" ]]; then
  echo "[deploy] refusing to deploy an uncommitted worktree" >&2
  exit 1
fi
git fetch origin main
commit_sha="${HTKI_RELEASE_SHA:-$(git rev-parse HEAD)}"
[[ "$commit_sha" =~ ^[a-f0-9]{40}$ ]] || { echo "[deploy] use a full release SHA" >&2; exit 1; }
git merge-base --is-ancestor "$commit_sha" origin/main || { echo "[deploy] release is not on origin/main" >&2; exit 1; }
if [[ -z "${HTKI_RELEASE_SHA:-}" && "$commit_sha" != "$(git rev-parse origin/main)" ]]; then
  echo "[deploy] push the exact release before deployment" >&2
  exit 1
fi
git diff --quiet "$commit_sha" -- rules scripts || { echo "[deploy] local release paths differ" >&2; exit 1; }

python_bin="${HTKI_PYTHON:-/home/magnetix/projects/xvx/xvx-venv/bin/python}"
validation_dir="$(mktemp -d "${TMPDIR:-/tmp}/htki-qrh-check.XXXXXXXX")"
trap 'rm -rf "$validation_dir"' EXIT
git archive "$commit_sha" rules scripts/rules | tar -x -C "$validation_dir"
"$python_bin" "$validation_dir/scripts/rules/generate.py" --check
test -f "$validation_dir/rules/domain-whitelist.json"

deploy_host="${HTKI_DEPLOY_HOST:-root@ai}"
docroot="${HTKI_DEPLOY_DOCROOT:-/var/www/htki}"
backup_dir="${HTKI_DEPLOY_BACKUP_DIR:-/var/backups/htki-website}"
short_sha="${commit_sha:0:12}"
timestamp="$(date -u +%Y%m%dT%H%M%SZ)"
staging="/tmp/htki-qrh-${short_sha}-${timestamp}"
echo "[deploy] source: magnetix-cgn/htki.qrh ${commit_sha}"
ssh "$deploy_host" "mkdir -p '$staging/rules' '$backup_dir'"
git archive "$commit_sha" rules | ssh "$deploy_host" "tar -x -C '$staging'"
# execute as root when using the existing root deployment identity.
ssh "$deploy_host" "
  set -euo pipefail
  test -f '$staging/rules/index.html'
  test -f '$staging/rules/rules.json'
  test -f '$staging/rules/domain-whitelist.json'
  test -d '$docroot'
  backup='$backup_dir/rules-${timestamp}-${short_sha}.tar.gz'
  if [ -d '$docroot/rules' ]; then
    tar -C '$docroot' -czf \"\$backup\" rules
  else
    tar -czf \"\$backup\" --files-from /dev/null
  fi
  mkdir -p '$docroot/rules'
  rsync -a --checksum '$staging/rules/' '$docroot/rules/'
  printf '%s %s %s %s\\n' '$timestamp' '$commit_sha' \"\$backup\" 'magnetix-cgn/htki.qrh' >> '$backup_dir/deploy.log'
  rm -rf '$staging'
  echo \"[deploy] backup: \$backup\"
"
echo "[deploy] Rules-only deployment completed; independent HTTPS verification required"
