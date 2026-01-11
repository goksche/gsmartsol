#!/bin/bash
# Test-Skript für alle Tests

set -e

echo "=== GSMartsol Tests ==="

echo ""
echo "1. Unit Tests..."
python manage.py test apps.tests.unit

echo ""
echo "2. Integration Tests..."
python manage.py test apps.tests.integration

echo ""
echo "3. E2E Tests..."
python manage.py test apps.tests.e2e

echo ""
echo "=== Alle Tests abgeschlossen ==="
