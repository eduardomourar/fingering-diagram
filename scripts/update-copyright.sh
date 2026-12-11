#!/usr/bin/env bash
# Bump the copyright year to the current year in fingeringdiagram.qml and LICENSE.
#
# Usage: scripts/update-copyright.sh
# Prints a line per file; a file with an already-current year is left untouched.
set -euo pipefail

cd "$(dirname "$0")/.."

YEAR=$(date +%Y)

update_file() {
  local file="$1" pattern="$2"
  local before
  before=$(cat "$file")
  sed -i.bak -E "$pattern" "$file"
  rm -f "${file}.bak"
  if [ "$before" = "$(cat "$file")" ]; then
    echo "Copyright year already up to date ($YEAR) in $file."
  else
    echo "Updated copyright year to $YEAR in $file."
  fi
}

update_file "fingeringdiagram.qml" \
  "s/Copyright \(c\) ([0-9]{4})-[0-9]{4} Eduardo Rodrigues/Copyright (c) \1-${YEAR} Eduardo Rodrigues/"
update_file "LICENSE" \
  "s/Copyright \(C\) [0-9]{4}  Eduardo Rodrigues/Copyright (C) ${YEAR}  Eduardo Rodrigues/"
