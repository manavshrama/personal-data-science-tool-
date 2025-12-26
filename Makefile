.PHONY: install-dev test docker-build docker-run

install-dev:
	python -m pip install --upgrade pip
	pip install -r requirements.txt
	@if [ -f requirements-dev.txt ]; then pip install -r requirements-dev.txt; fi

test:
	pytest -q

# Build a local Docker image (uses root project Dockerfile)
docker-build:
	docker build -t ai-chatbot:latest .

# Run the app locally in Docker and expose it on localhost:8501
docker-run:
	docker run --rm -p 8501:8501 ai-chatbot:latest

