#!/bin/bash
# Create the Meilisearch index for a release if it does not exist yet.
#
# Usage: scripts/create-search-index.sh <release>
#   <release> is the index name, such as 98 or dev.
#   MEILISEARCH_HOST_URL and MEILISEARCH_API_KEY (the admin API key) must be set.
#
# conf.py uses Meilisearch for a release only when its index exists at build
# time; scripts/scrape-search.sh fills the index once the site is published.
set -euo pipefail

usage() {
    echo "usage: $0 <release>   (for example: $0 98)" >&2
    exit 2
}
[ $# -eq 1 ] && [[ $1 =~ ^([0-9]+|dev)$ ]] || usage
release=$1
: "${MEILISEARCH_HOST_URL:?set MEILISEARCH_HOST_URL}"
: "${MEILISEARCH_API_KEY:?set MEILISEARCH_API_KEY to the admin API key}"
host=${MEILISEARCH_HOST_URL%/}

# The key goes through a curl config on a pipe, keeping it out of the process list.
api() {
    curl -sS -K <(printf 'header = "Authorization: Bearer %s"\n' "$MEILISEARCH_API_KEY") "$@"
}
json_field() {
    python3 -c 'import json, sys; print(json.load(sys.stdin)[sys.argv[1]])' "$1"
}

status=$(api -o /dev/null -w '%{http_code}' "$host/indexes/$release")
case $status in
    200) echo "Search index $release already exists"; exit 0 ;;
    404) ;;
    *) echo "Checking search index $release failed: HTTP $status" >&2; exit 1 ;;
esac

task=$(api -f -X POST -H 'Content-Type: application/json' \
    --data "{\"uid\": \"$release\", \"primaryKey\": \"objectID\"}" \
    "$host/indexes" | json_field taskUid)

# Index creation is asynchronous, and the docs build looks for the index right away.
for _ in $(seq 30); do
    state=$(api -f "$host/tasks/$task" | json_field status)
    case $state in
        succeeded) echo "Created search index $release"; exit 0 ;;
        failed | canceled) echo "Creating search index $release $state (task $task)" >&2; exit 1 ;;
    esac
    sleep 2
done
echo "Creating search index $release did not finish within a minute (task $task)" >&2
exit 1
