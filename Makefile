.PHONY: install run dev clean help

# Default port
PORT ?= 8080

help:
	@echo "Available commands:"
	@echo "  make install    - Install dependencies using uv sync"
	@echo "  make run        - Run the application in production mode"
	@echo "  make dev        - Run the application in development mode with auto-reload"
	@echo "  make clean      - Remove virtual environment and cache files"

install:
	@echo "Installing dependencies with uv..."
	uv sync

run:
	@echo "Starting application on port $(PORT)..."
	PORT=$(PORT) uv run uvicorn text_to_qr.main:app --host 0.0.0.0 --port $(PORT)

dev:
	@echo "Starting application in development mode on port $(PORT)..."
	PORT=$(PORT) uv run uvicorn text_to_qr.main:app --host 0.0.0.0 --port $(PORT) --reload

clean:
	@echo "Cleaning up..."
	rm -rf .venv
	rm -rf __pycache__
	rm -rf src/text_to_qr/__pycache__
	rm -rf .pytest_cache
	rm -rf *.egg-info
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@echo "Cleanup complete!"
