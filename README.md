# Vehicles Fleet API

RESTful API for Mexican truck transportation fleet management.

## Quick Start

### Prerequisites
- Docker and Docker Compose installed
- Python 3.11+ (for local development)

### Setup and Run

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd vehicles_fleet_api_project
   ```

2. **Start with Docker Compose**
   ```bash
   docker-compose up
   ```

   The application will:
   - Start FastAPI on `http://localhost:8000`
   - Start MongoDB on `localhost:27017`
   - Auto-reload when code changes

3. **Access the API**
   - API Documentation (Swagger): http://localhost:8000/docs
   - Alternative Docs (ReDoc): http://localhost:8000/redoc
   - Health Check: http://localhost:8000/health

### Local Development (without Docker)

1. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Copy environment file**
   ```bash
   cp .env.example .env
   ```

4. **Start MongoDB separately** (or use Docker)
   ```bash
   docker run -d -p 27017:27017 mongo:7.0
   ```

5. **Run the application**
   ```bash
   uvicorn src.main:app --reload
   ```

## Running Tests

```bash
# All tests
pytest

# Unit tests only (no Docker required)
pytest -m "not integration"

# Integration tests (requires docker-compose up)
pytest -m "integration"

# With coverage report
pytest --cov=src --cov-report=term-missing
```

## API Endpoints

### Health Check
- `GET /health` - Service status and database connectivity

### Vehicles (Coming in T002+)
- `GET /api/v1/vehicles` - List all vehicles (paginated)
- `GET /api/v1/vehicles/{id}` - Get specific vehicle
- `POST /api/v1/vehicles` - Create new vehicle
- `PUT /api/v1/vehicles/{id}` - Update vehicle
- `DELETE /api/v1/vehicles/{id}` - Delete vehicle

## Project Structure

```
├── src/
│   ├── main.py                 # FastAPI app initialization
│   ├── config.py               # Configuration and settings
│   ├── models/                 # Pydantic schemas and data models
│   ├── services/               # Business logic layer
│   ├── repositories/           # Database layer
│   ├── routes/                 # API endpoints
│   │   └── health.py           # Health check route
│   └── utils/
│       ├── database.py         # MongoDB connection
│       ├── errors.py           # Custom exceptions
│       └── validators.py       # Field validators
├── tests/                      # Test suite
├── specs/                      # Specification documents
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Docker image definition
├── docker-compose.yml          # Docker Compose configuration
└── README.md                   # This file
```

## Configuration

Configure the application via environment variables in `.env`:

- `API_HOST` - Server hostname (default: 0.0.0.0)
- `API_PORT` - Server port (default: 8000)
- `DEBUG` - Debug mode (default: False)
- `MONGODB_URL` - MongoDB connection string
- `MONGODB_TEST_URL` - MongoDB test database URL

## Development Workflow

This project follows Spec-Driven Development (SDD) methodology:

1. **RED** - Write failing tests based on acceptance criteria
2. **GREEN** - Implement features to pass tests
3. **VERIFY** - Verify against specifications

See `specs/` folder for detailed specifications.

## Troubleshooting

### MongoDB Connection Failed
- Ensure MongoDB container is running: `docker-compose ps`
- Check MongoDB logs: `docker-compose logs mongodb`
- Verify connection string in `.env`

### Port Already in Use
- Change port in `.env`: `API_PORT=8001`
- Or kill existing process: `lsof -i :8000 | kill`

### Python Import Errors
- Ensure you're in virtual environment: `source venv/bin/activate`
- Reinstall dependencies: `pip install -r requirements.txt`

## Support

For issues and questions, refer to the specifications in `specs/` folder.
