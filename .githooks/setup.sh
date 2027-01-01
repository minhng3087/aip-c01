#!/bin/sh
# Run once after cloning: sh .githooks/setup.sh
# Changes the settings of this repository only, never the global ones.
cd "$(dirname "$0")/.." || exit 1
. ./.githooks/identity.sh
git config --local user.email "$ALLOWED_EMAIL" &&
git config --local core.hooksPath .githooks &&
echo "This repository now commits as $ALLOWED_EMAIL"
