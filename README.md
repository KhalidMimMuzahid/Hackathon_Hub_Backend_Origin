# OnChain FastAPI Application 

A modern FastAPI application with GraphQL support, PostgreSQL database, and Docker containerization for blockchain/onchain development.

## 🚀 Quick Start with Docker (Recommended)

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) (20.10+)
- [Docker Compose](https://docs.docker.com/compose/install/) (2.0+)
- [Git](https://git-scm.com/downloads)

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd onchain_fastapi
```

### 2. Start the Application

```bash
# Build and start all services
docker-compose up -d

# View logs (optional)
docker-compose logs -f
```

### 3. Access the Application

- **API Documentation**: http://localhost:8000/docs
- **GraphQL Playground**: http://localhost:8000/graphql
- **Database**: localhost:5432 (username: `postgres`, password: `test1234`, database: `hub`)

### 4. Stop the Application

```bash
docker-compose down
```

## 🛠️ Development Setup (Local)

If you prefer to run the application locally without Docker:

### Prerequisites

- Python 3.11+
- PostgreSQL 14+
- Git

### 1. Clone and Setup Environment

```bash
git clone <your-repository-url>
cd onchain_fastapi

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Database Setup

```bash
# Install PostgreSQL (if not already installed)
# macOS: brew install postgresql
# Ubuntu: sudo apt-get install postgresql postgresql-contrib
# Windows: Download from https://www.postgresql.org/download/

# Create database
createdb hub

# Or using psql:
psql -U postgres -c "CREATE DATABASE hub;"
```

### 3. Environment Configuration

```bash
# Copy environment file
cp .env.example .env

# Edit .env file with your database credentials
# DB_USER=postgres
# DB_PASS=your_password
# DB_NAME=hub
# DB_PORT=5432
# DB_HOST=localhost
# JWT_SECRET=your_secret_key
# JWT_ALGORITHM=HS256
```

### 4. Run the Application

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## 📁 Project Structure

```text
onchain_fastapi/
├── app/                          # Main application directory
│   ├── __init__.py
│   ├── main.py                   # FastAPI application entry point
│   ├── config.py                 # Configuration settings
│   ├── database.py               # Database connection and setup
│   ├── common/                   # Common utilities
│   ├── dependencies/             # Dependency injection
│   ├── exceptions/               # Custom exception handlers
│   ├── graphqlSchema/            # GraphQL schema definitions
│   ├── middlewares/              # Custom middlewares
│   ├── modules/                  # Feature modules
│   │   └── users/               # User management module
│   ├── responses/               # Response models
│   ├── routes/                  # API routes
│   └── utils/                   # Utility functions
├── docker-compose.yml           # Docker Compose configuration
├── Dockerfile                   # Docker image definition
├── Dockerfile.prod             # Production Docker image
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables
├── .dockerignore              # Docker ignore file
├── Makefile                   # Convenience commands
└── README.md                  # This file
```

## 🔧 Available Commands

### Docker Commands

```bash
# Start development environment
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Rebuild images
docker-compose build

# Access web container shell
docker-compose exec web bash

# Access database shell
docker-compose exec db psql -U postgres -d hub
```

### Make Commands (if Make is installed)

```bash
make help          # Show all available commands
make up            # Start development environment
make down          # Stop development environment
make logs          # Show logs
make shell         # Open shell in web container
make clean         # Clean up containers and images
make db-shell      # Access database shell
make db-backup     # Backup database
```

## 🌐 API Endpoints

### REST API
- **Base URL**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **OpenAPI JSON**: http://localhost:8000/openapi.json

### GraphQL
- **Endpoint**: http://localhost:8000/graphql
- **Playground**: http://localhost:8000/graphql (interactive GraphQL IDE)

### Authentication
Most endpoints require authentication. The application uses JWT tokens for authentication.

## 🗄️ Database

### Connection Details
- **Host**: localhost (or `db` in Docker)
- **Port**: 5432
- **Database**: hub
- **Username**: postgres
- **Password**: test1234 (development)

### Database Operations

```bash
# Backup database (Docker)
docker-compose exec db pg_dump -U postgres hub > backup.sql

# Restore database (Docker)
docker-compose exec -T db psql -U postgres -d hub < backup.sql

# Access database shell
docker-compose exec db psql -U postgres -d hub
```

## 🔐 Environment Variables

Create a `.env` file in the root directory with the following variables:

```env
# Database Configuration
DB_USER=postgres
DB_PASS=test1234
DB_NAME=hub
DB_PORT=5432
DB_HOST=db

# JWT Configuration
JWT_SECRET=your_super_secret_jwt_key_change_this_in_production
JWT_ALGORITHM=HS256
```

## 🚀 Production Deployment

### Using Production Docker Setup

```bash
# Copy production environment template
cp .env.prod.example .env.prod

# Edit .env.prod with your production values
# Update passwords, secrets, and domain settings

# Start production environment
docker-compose -f docker-compose.prod.yml up -d
```

### Production Considerations

1. **Security**:
   - Change default passwords
   - Use strong JWT secrets (minimum 32 characters)
   - Configure SSL certificates
   - Set up firewall rules

2. **Performance**:
   - Use production WSGI server (included in production Docker)
   - Configure database connection pooling
   - Set up caching (Redis)
   - Use CDN for static assets

3. **Monitoring**:
   - Set up logging aggregation
   - Configure health checks
   - Monitor database performance
   - Set up alerts

## 🧪 Testing

### Running Tests

```bash
# Using Docker
docker-compose exec web python -m pytest

# Local development
pytest

# With coverage
pytest --cov=app
```

### API Testing

You can test the API using the interactive documentation at http://localhost:8000/docs or with curl:

```bash
# Health check (if available)
curl http://localhost:8000/health

# Get API documentation
curl http://localhost:8000/docs
```

## 🐛 Troubleshooting

### Common Issues

1. **Port already in use**:
   ```bash
   # Check what's using port 8000
   lsof -i :8000
   # Kill the process or change port in docker-compose.yml
   ```

2. **Database connection issues**:
   ```bash
   # Check database container status
   docker-compose ps
   # View database logs
   docker-compose logs db
   ```

3. **Permission issues**:
   ```bash
   # Reset file permissions
   sudo chown -R $USER:$USER .
   ```

4. **Container build issues**:
   ```bash
   # Clean rebuild
   docker-compose down
   docker-compose build --no-cache
   docker-compose up -d
   ```

### Logs and Debugging

```bash
# View all logs
docker-compose logs

# View specific service logs
docker-compose logs web
docker-compose logs db

# Follow logs in real-time
docker-compose logs -f

# Execute commands in running container
docker-compose exec web bash
```

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Docker Documentation](https://docs.docker.com/)
- [GraphQL Documentation](https://graphql.org/learn/)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

If you encounter any issues or have questions:

1. Check the [Troubleshooting](#-troubleshooting) section
2. Search existing issues in the repository
3. Create a new issue with detailed information about the problem

---




promote user to admin (first admin): [psql inside Docker container]:
List running containers:

docker ps (you will see all running containers)

docker exec -it <postgres_container_name_or_id> psql -U <your_postgres_user> -d <your_db_name>

example:    docker exec -it 8fb4bac2171b psql -U postgres -d hub

Run SQL:
UPDATE users SET role = 'admin' WHERE phone = '+8801716204599';

Confirm:
SELECT id, phone, role FROM users WHERE role = 'admin';
SELECT id, phone, role, "userName" FROM users WHERE "userName" = 'khalid';




**Happy coding! 🚀**
