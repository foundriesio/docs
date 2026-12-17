#!/bin/bash
# Rebuild the Meilisearch index for one published release of the docs.
#
# Usage: scripts/scrape-search.sh <release>
#   <release> is the site folder and index name, such as 98 or dev.
#   MEILISEARCH_HOST_URL and MEILISEARCH_API_KEY (the admin API key) must be set.
#
# docs-scraper deletes the index before rebuilding it, so search for that
# release is empty until the run finishes.
set -euo pipefail

usage() {
    echo "usage: $0 <release>   (for example: $0 98, $0 dev)" >&2
    exit 2
}
[ $# -eq 1 ] && [[ $1 =~ ^([0-9]+|dev)$ ]] || usage
release=$1
: "${MEILISEARCH_HOST_URL:?set MEILISEARCH_HOST_URL}"
: "${MEILISEARCH_API_KEY:?set MEILISEARCH_API_KEY to the admin API key}"

repo=$(cd "$(dirname "$0")/.." && pwd)
log=$(mktemp)
trap 'rm -f "$log"' EXIT

# Public resolvers: a home router dropped lookups during long scrapes.
docker run --rm --dns 1.1.1.1 --dns 8.8.8.8 \
    -e MEILISEARCH_HOST_URL -e MEILISEARCH_API_KEY \
    -e RELEASE="$release" -e PYTHONUNBUFFERED=1 \
    -v "$repo/scraper.json:/scraper.json:ro" \
    getmeili/docs-scraper:v0.12.12@sha256:1de9f33272d53ed5ddcb9890bb0454d8ff227de76cd2c87e3d1bb84810e4e516 \
    sh -c 'sed -e "s/INDEX_VERSION/$RELEASE/" \
               -e "s#docs.foundries.io/RELEASE/#docs.foundries.io/$RELEASE/#" \
               /scraper.json > config.json &&
           pipenv run ./docs_scraper config.json' 2>&1 | tee "$log"

# The scraper drops a page's records when an upload fails and still exits 0.
failed=$(grep -c "Spider error" "$log" || true)
if [ "$failed" -ne 0 ]; then
    echo "$failed page(s) were not indexed; run $0 $release again" >&2
    exit 1
fi
