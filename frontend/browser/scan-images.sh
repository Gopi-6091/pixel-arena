#!/bin/sh
# Run against the exact images from an isolated, running Compose project.
set -eu
project=${1:?Provide the Compose project name}
scanner=aquasec/trivy@sha256:6c905f47039ccead7e05e9c452b9a880e02d5a410d7eb6b70fa71fd9f7f54a36
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$work/cache"
# Keep the disposable database removable by the Linux runner after Docker exits.
runner="$(id -u):$(id -g)"
docker run --rm --user "$runner" -e HOME=/cache -v "$work/cache:/cache" "$scanner" image --cache-dir /cache --download-db-only --no-progress
result=0
for service in api web; do
    id=$(docker compose -f compose.yaml -p "$project" images -q "$service")
    test -n "$id"
    id="sha256:${id#sha256:}"
    echo "Scanning $service ($id)"
    docker image save -o "$work/image.tar" "$id"
    if ! docker run --rm --user "$runner" -e HOME=/cache --network none -v "$work/cache:/cache" -v "$work/image.tar:/image.tar:ro" \
        "$scanner" image --cache-dir /cache --skip-db-update --input /image.tar \
        --scanners vuln --severity HIGH,CRITICAL --exit-code 1 --no-progress; then
        result=1
    fi
done
exit "$result"
