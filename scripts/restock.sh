#!/bin/bash

# This script automates the process of managing inventory item quantities.
# It reads item details from a CSV file and update inventory.
# CSV structure: name,price,quantity,category_name,sku with first line as header (sku is optional).
# Non existent items will be created, existing items will have their quantities and prices updated.
# To lower the quantity, use a negative number.
# Usage: ./restock.sh [csv_file] [api_url]

#Log file creation and date entry
LOG_FILE="restock_log.txt"
touch "$LOG_FILE"
ENTRY_DATE=$(date +"%Y-%m-%d %T")

exec > >(tee -a "$LOG_FILE") 2>&1

echo "$ENTRY_DATE"

CSV=${1:-"dostawa.csv"}
URL=${2:-"http://127.0.0.1:8000/api/employee/products"}

echo $URL
echo $CSV

if [ ! -f "$CSV" ]; then
  echo "CSV file not found: $CSV" >&2
  exit 1
fi

PYTHON_BIN=""
if command -v python >/dev/null 2>&1; then
  PYTHON_BIN=python
elif command -v python3 >/dev/null 2>&1; then
  PYTHON_BIN=python3
else
  echo "Python is required to generate JSON payloads safely." >&2
  exit 1
fi

PAYLOAD=$(mktemp "${TMPDIR:-/tmp}/restock_payload.XXXXXX") || {
  echo "Unable to create temporary payload file." >&2
  exit 1
}
trap 'rm -f -- "$PAYLOAD"' EXIT HUP INT TERM

while IFS=',' read -r NAME PRICE QUANTITY CATEGORY SKU || [ -n "$NAME" ]; do
  NAME=$(printf '%s' "$NAME" | tr -d '\r')
  NAME=${NAME#$'\xef\xbb\xbf'}
  PRICE=$(printf '%s' "$PRICE" | tr -d '\r')
  QUANTITY=$(printf '%s' "$QUANTITY" | tr -d '\r')
  CATEGORY=$(printf '%s' "$CATEGORY" | tr -d '\r')
  SKU=$(printf '%s' "$SKU" | tr -d '\r')

  if [ "$NAME" = "Name" ] || [ -z "$NAME" ]; then
    continue
  fi

  echo "Restocking item: $NAME, Price: $PRICE, Quantity: $QUANTITY, Category: $CATEGORY, SKU: ${SKU:-<auto>}"

  if ! "$PYTHON_BIN" - "$NAME" "$PRICE" "$QUANTITY" "$CATEGORY" "$SKU" "$PAYLOAD" <<'PY'
import json
import sys
from decimal import Decimal

name, price, quantity, category, sku, payload = sys.argv[1:]
data = {
    "name": name,
    "price": str(Decimal(price)),
    "quantity": int(quantity),
    "category_name": category,
}
if sku.strip():
    data["sku"] = sku.strip()
with open(payload, "w", encoding="utf-8") as output:
    json.dump(data, output, ensure_ascii=False)
PY
  then
    echo "Failed to generate JSON payload." >&2
    exit 1
  fi

  CURL_AUTH_ARGS=()
  if [ -n "${WAREHOUSE_API_TOKEN:-}" ]; then
    CURL_AUTH_ARGS=(-H "Authorization: Bearer $WAREHOUSE_API_TOKEN")
  fi

  if ! curl --fail --silent --show-error -X 'POST' "$URL" \
    "${CURL_AUTH_ARGS[@]}" \
    -H 'Content-Type: application/json; charset=utf-8' \
    --data-binary "@$PAYLOAD"; then
    echo "Restock request failed for: $NAME" >&2
    exit 1
  fi

  echo -e "\n----------------------------"
done < <(tail -n +2 "$CSV" | grep -v '^$')

echo "$ENTRY_DATE" >> "$LOG_FILE"