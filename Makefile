.PHONY: install backend web all stop clean

install:
	@echo "Installing dependencies for all services"
	cd backend && uv sync
	cd web && npm install --force

all:
	backend web

backend:
	@echo "Starting backend"
	cd backend && uv run uvicorn src.main:app --reload --port 8000 --proxy-headers --forwarded-allow-ips "*" &

web:
	@echo "Starting web"
	cd web && npm run dev &

stop:
	@echo "Stopping all services"
	@echo "Stopping backend"
	-pkill -f 'uvicorn.*8000'
	@echo "Stopping web"
	-pkill -f 'node.*web'
	@echo "\033[1;32m🛑 All services stopped\033[0m"

clean:
	@echo "Cleaning temporary files"
	rm -f backend.log frontend.log
	@echo "\033[1;32m✓ Cleanup complete\033[0m"
