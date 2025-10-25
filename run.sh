#!/bin/bash

# Kill processes on ports 3000 and 8000
echo "🧹 Clearing ports..."
lsof -ti:3000 | xargs kill -9 2>/dev/null || true
lsof -ti:8000 | xargs kill -9 2>/dev/null || true

sleep 1

# Install/sync dependencies
echo "📦 Syncing dependencies..."
cd backend && uv sync --quiet

# Start backend on port 8000
echo "🚀 Starting backend on port 8000..."
uv run uvicorn src.main:app --reload --port 8000 &

# Start frontend on port 3000
echo "🚀 Starting frontend on port 3000..."
cd ../web && PORT=3000 npm run dev &

echo ""
echo "✅ Services starting..."
echo "   Frontend: http://localhost:3000"
echo "   Backend:  http://localhost:8000"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for user interrupt
wait
