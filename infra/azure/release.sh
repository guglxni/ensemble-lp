#!/usr/bin/env bash
# Promote a tested ACR digest to the existing app from the production GitHub job.
set -euo pipefail

revision="${1:?Expected the source commit SHA}"
image="${2:?Expected a registry image digest}"
[[ "$revision" =~ ^[0-9a-f]{40}$ && "$image" =~ @sha256:[0-9a-f]{64}$ ]]

app_args=(--resource-group "${AZURE_RESOURCE_GROUP:?}" --name "${AZURE_CONTAINER_APP:?}")
candidate="gh-${GITHUB_RUN_ID:?}-${GITHUB_RUN_ATTEMPT:?}"
smoke="$(dirname "$0")/smoke.py"

app_state() {
  az containerapp show "${app_args[@]}" -o json --query '{
    latest:properties.latestRevisionName,
    ready:properties.latestReadyRevisionName,
    image:properties.template.containers[0].image,
    host:properties.configuration.ingress.fqdn,
    mode:properties.configuration.activeRevisionsMode
  }'
}

update_image() {
  az containerapp update "${app_args[@]}" --image "$1" --revision-suffix "$2" --only-show-errors -o none
}

# Recheck after publishing the image, immediately before changing the app.
main="$(git ls-remote --exit-code origin refs/heads/main)"
if [[ "${main%%$'\t'*}" != "$revision" ]]; then
  echo "A newer commit is already on main. Skipping deployment."
  exit 0
fi

previous="$(app_state)"
if ! jq -e '.mode == "Single" and .ready != null and .latest == .ready' <<< "$previous" >/dev/null; then
  echo "Expected a ready Container App in single-revision mode." >&2
  exit 1
fi
origin="https://$(jq -er '.host' <<< "$previous")"
previous_image="$(jq -er '.image' <<< "$previous")"
previous_sha="$(curl -fsS --retry 3 --retry-all-errors --retry-delay 3 --max-time 20 "$origin/release.json" |
  jq -er '.revision | select(test("^[0-9a-f]{40}$"))')"
echo "Previously served $previous_sha from $previous_image."

if [[ "$image" == "$previous_image" ]]; then
  python3 "$smoke" "$origin" "$revision"
elif update_image "$image" "$candidate" && python3 "$smoke" "$origin" "$revision"; then
  echo "Deployed $image."
else
  echo "::error::Release failed verification. Checking whether rollback is safe."
  current="$(app_state)"
  if jq -e --arg latest "${AZURE_CONTAINER_APP}--$candidate" --arg image "$image" \
    '.latest == $latest and .image == $image' <<< "$current" >/dev/null; then
    update_image "$previous_image" "rb-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}"
    python3 "$smoke" "$origin" "$previous_sha"
    echo "Restored and verified $previous_sha."
  else
    echo "The candidate is not the latest revision. Inspect Azure before retrying." >&2
  fi
  exit 1
fi

if [[ -n "${GITHUB_OUTPUT:-}" ]]; then
  echo "url=$origin" >> "$GITHUB_OUTPUT"
fi
if [[ -n "${GITHUB_STEP_SUMMARY:-}" ]]; then
  printf 'Deployed [EnsembleLP](%s) at %s.\n\nImage %s\n' "$origin" "$revision" "$image" >> "$GITHUB_STEP_SUMMARY"
fi
