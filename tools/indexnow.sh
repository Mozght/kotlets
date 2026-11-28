#!/usr/bin/env bash
# Submit every URL in sitemap.xml to IndexNow for downloadplanner.com.
# The key file is a 32-hex .txt in the repository root. This script prints
# the HTTP status only — not the key.
set -euo pipefail

root="$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)"
key_file=""
shopt -s nullglob
for f in "$root"/*.txt; do
  base="$(basename "$f" .txt)"
  if [[ "$base" =~ ^[0-9a-f]{32}$ ]]; then
    key_file="$f"
    break
  fi
done

if [[ -z "$key_file" ]]; then
  echo "IndexNow key file not found in the repository root" >&2
  exit 1
fi

key="$(tr -d '[:space:]' < "$key_file")"
host="downloadplanner.com"
sitemap="$root/sitemap.xml"
if [[ ! -f "$sitemap" ]]; then
  echo "sitemap.xml not found" >&2
  exit 1
fi

payload="$(python3 - "$sitemap" "$host" "$key" <<'PY'
import json, sys, xml.etree.ElementTree as ET
sitemap, host, key = sys.argv[1:]
ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
locs = [el.text.strip() for el in ET.parse(sitemap).findall(".//sm:loc", ns) if el.text]
if not locs:
    sys.exit("sitemap has no URLs")
print(json.dumps({
    "host": host,
    "key": key,
    "keyLocation": f"https://{host}/{key}.txt",
    "urlList": locs,
}))
PY
)"

tmp="$(mktemp)"
code="$(curl -sS -o "$tmp" -w "%{http_code}" \
  -X POST "https://api.indexnow.org/indexnow" \
  -H "Content-Type: application/json; charset=utf-8" \
  --data-binary "$payload")"
# Redact the key if a response body echoes it.
if [[ -n "$key" ]]; then
  sed -i "s/${key}/[key]/g" "$tmp" || true
fi
echo "HTTP ${code}"
if [[ "$code" != "200" && "$code" != "202" ]]; then
  echo "IndexNow response (key redacted):" >&2
  cat "$tmp" >&2
  rm -f "$tmp"
  exit 1
fi
rm -f "$tmp"
