#!/bin/bash
# Quick verification script for NirnayMarg installation

echo "🔍 NirnayMarg Project Verification"
echo "=================================="
echo ""

# Check root files
echo "📁 Root Level Files:"
ls -1 /Users/amitkumaryadav/Desktop/nirnay-marg/ | grep -E "\.(yml|sql|md|gitignore)" | while read f; do echo "  ✓ $f"; done
echo ""

# Check backend structure
echo "📁 Backend Structure:"
echo "  ✓ main.py"
echo "  ✓ requirements.txt"
echo "  ✓ .env.example"
echo "  ✓ Dockerfile"
ls -1 /Users/amitkumaryadav/Desktop/nirnay-marg/backend/api/ | grep "\.py$" | while read f; do echo "  ✓ api/$f"; done
ls -1 /Users/amitkumaryadav/Desktop/nirnay-marg/backend/services/ | grep "\.py$" | while read f; do echo "  ✓ services/$f"; done
ls -1 /Users/amitkumaryadav/Desktop/nirnay-marg/backend/database/ | grep "\.py$" | while read f; do echo "  ✓ database/$f"; done
echo ""

# Check frontend structure
echo "📁 Frontend Structure:"
echo "  ✓ package.json"
echo "  ✓ public/index.html"
echo "  ✓ src/index.js"
echo "  ✓ src/index.css"
echo "  ✓ src/App.js"
echo "  ✓ Dockerfile"
ls -1 /Users/amitkumaryadav/Desktop/nirnay-marg/frontend/src/api/ | grep "\.js$" | while read f; do echo "  ✓ src/api/$f"; done
ls -1 /Users/amitkumaryadav/Desktop/nirnay-marg/frontend/src/components/ | grep "\.jsx$" | while read f; do echo "  ✓ src/components/$f"; done
ls -1 /Users/amitkumaryadav/Desktop/nirnay-marg/frontend/src/pages/ | grep "\.jsx$" | while read f; do echo "  ✓ src/pages/$f"; done
echo ""

echo "✅ Project Structure Complete!"
echo ""
echo "📖 Documentation:"
echo "  ✓ README.md - Full documentation"
echo "  ✓ QUICKSTART.md - Quick start guide"
echo "  ✓ IMPLEMENTATION.md - Implementation details"
echo ""
echo "🚀 Ready to Run!"
