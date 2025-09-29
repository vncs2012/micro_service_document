# Micro Service Document

This is a document processing microservice developed in Python using Clean Architecture.

## Documentation

- [Portuguese](README.pt.md)
- [English](README.en.md)

## Quick Start

1. Install dependencies: `poetry install`
2. Start services: `docker-compose up -d`
3. Run migrations: `poetry run alembic upgrade head`
4. Start consumer: `poetry run python main.py`
5. Send test data: `poetry run python generete_data.py`
