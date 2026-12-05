#!/bin/sh
set -e
cd "$(dirname "$0")/.."
node --test tests/streaks.test.js
node tests/e2e.js
