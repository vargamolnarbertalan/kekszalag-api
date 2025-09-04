# Makefile for Kékszalag API Parser

.PHONY: help install install-dev test lint format clean build run

help: ## Show this help message
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install production dependencies
	pip install -r requirements.txt
	python -m playwright install --with-deps

install-dev: ## Install development dependencies
	pip install -r requirements.txt
	python -m playwright install --with-deps
	pip install black flake8 mypy pytest

test: ## Run tests
	pytest tests/ -v

lint: ## Run linting
	flake8 src/
	mypy src/

format: ## Format code with black
	black src/

format-check: ## Check code formatting
	black --check src/

clean: ## Clean build artifacts
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf __pycache__/
	rm -rf src/__pycache__/
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

build: ## Build executable with PyInstaller
	pyinstaller kekszalagApi.spec

run: ## Run the application
	python main.py

run-dev: ## Run with development logging
	PYTHONPATH=. python -c "from src.main import main; main()"

logs: ## Show recent logs
	tail -f logs/kekszalag.log

setup: install-dev ## Complete development setup
	@echo "Development environment setup complete!"
	@echo "Run 'make run' to start the application"
