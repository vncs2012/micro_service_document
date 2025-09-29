# Micro Service Document

This is a document processing microservice developed in Python using Clean Architecture. The service consumes messages from a RabbitMQ queue, processes documents, and stores them in a PostgreSQL database.

## Architecture

The project follows Clean Architecture principles, with clear separation of responsibilities:

- **Entities (Models)**: Represent domain data (Document).
- **Use Cases (Services)**: Contain business logic (DocumentService).
- **Adapters (Repositories)**: Abstract data access (PostgresDBRepository, MongoDBRepository).
- **Frameworks (Connections)**: Interfaces with external systems (RabbitMQ, PostgreSQL, MongoDB, Redis).

## Technologies Used

- **Python 3.13+**
- **SQLAlchemy** for ORM
- **Pika** for RabbitMQ
- **PyMongo** for MongoDB
- **Alembic** for database migrations
- **Poetry** for dependency management
- **Docker** for containerization

## Prerequisites

- Docker and Docker Compose
- Python 3.13+
- Poetry

## Installation and Configuration

1. **Clone the repository and navigate to the directory:**
   ```bash
   git clone <repository-url>
   cd micro-document
   ```

2. **Install dependencies with Poetry:**
   ```bash
   poetry install
   ```

3. **Configure environment variables:**
   Copy the `.env` file and adjust the settings as necessary.

4. **Start external services with Docker Compose:**
   ```bash
   docker-compose up -d
   ```
   This will start:
   - PostgreSQL on port 5433
   - MongoDB on port 27017
   - RabbitMQ on port 5672 (management on 15672)
   - Redis on port 6379

5. **Run database migrations:**
   ```bash
   poetry run alembic upgrade head
   ```

## How to Use

### 1. Start the Consumer

To start the microservice and begin consuming messages from the RabbitMQ queue:

```bash
poetry run python main.py
```

The service will listen to the `document_queue` queue and automatically process received messages.

### 2. Send Test Messages

To generate and send test messages to the queue:

```bash
poetry run python generete_data.py
```

This script generates 100,000 example messages with document data (farms, slaughterhouses, etc.) and publishes them to the queue.

### 3. Message Structure

Messages must be sent in JSON format following the IPE standard (from the project [https://github.com/kennedyarantes/ipe](https://github.com/kennedyarantes/ipe)). Example structure:

```json
{
  "version": "2.0",
  "type": "document",
  "status": "active",
  "validity": "invalid",
  "content": ["Farm ABC", "Slaughterhouse XYZ", "2023-05-15T10:30:00Z"],
  "signature": "QmFzZTY0U2lnbmF0dXJl",
  "created_at": "2023-05-15T10:30:00Z",
  "hash": "uuid-string",
  "url_validation": "https://validation.micro.org/doc/uuid",
  "pass_key": "ATA",
  "modified_at": "2023-05-15T11:00:00Z",
  "modified_by": "Inspector-1234"
}
```

### 4. Validation and Processing

- The service validates the message signature (currently always returns `true`).
- If valid, the document is inserted into the PostgreSQL database.
- Logs are generated to track processing.

### 5. Monitoring

- **RabbitMQ Management**: Access `http://localhost:15672` (user: guest, password: guest) to monitor queues and messages.
- **Logs**: The service generates detailed logs in the console during processing.

## Development

### Run Tests

```bash
poetry run pytest
```

### Add New Dependencies

```bash
poetry add <package>
```

### Create New Migration

```bash
poetry run alembic revision --autogenerate -m "Migration description"
```

## Project Structure

```
micro-document/
├── connection/          # External system connections
├── consumer/            # Message consumers
├── models/              # Data models (Entities)
├── repositories/        # Data repositories (Adapters)
├── services/            # Business services (Use Cases)
├── migrations/          # Database migrations
├── main.py              # Entry point
├── generete_data.py     # Script to generate test data
├── docker-compose.yml   # Docker configuration
├── pyproject.toml       # Poetry dependencies and configuration
└── README.md
```

## Contributing

1. Fork the project
2. Create a branch for your feature (`git checkout -b feature/new-feature`)
3. Commit your changes (`git commit -am 'Add new feature'`)
4. Push to the branch (`git push origin feature/new-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License. See the LICENSE file for more details.
