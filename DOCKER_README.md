# OnChain FastAPI Docker Setup

This document explains how to run your OnChain FastAPI application using Docker.

## Prerequisites

- Docker Engine 20.10+
- Docker Compose 2.0+
- Make (optional, for convenience commands)

## Quick Start

### Development Environment

1. **Clone and navigate to the project:**
   ```bash
   cd onchain_fastapi
   ```

2. **Start the development environment:**
   ```bash
   # Using docker-compose directly
   docker-compose up -d

   # Or using Make
   make up
   ```

3. **Access the application:**
   - API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - GraphQL Playground: http://localhost:8000/graphql

4. **View logs:**
   ```bash
   docker-compose logs -f
   # Or
   make logs
   ```

### Production Environment

1. **Create production environment file:**
   ```bash
   cp .env.prod.example .env.prod
   # Edit .env.prod with your production values
   ```

2. **Build and start production environment:**
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   # Or
   make prod-up
   ```

## File Structure

```
├── Dockerfile              # Development Dockerfile
├── Dockerfile.prod         # Production Dockerfile (multi-stage)
├── docker-compose.yml      # Development compose file
├── docker-compose.prod.yml # Production compose file
├── .dockerignore          # Files to exclude from Docker build
├── .env                   # Development environment variables
├── .env.prod.example      # Production environment template
├── nginx.conf             # Nginx configuration for production
├── Makefile              # Convenience commands
└── DOCKER_README.md      # This file
```

## Environment Variables

### Development (.env)
- `DB_USER`: Database username
- `DB_PASSWORD`: Database password
- `DB_NAME`: Database name
- `DB_PORT`: Database port
- `JWT_SECRET`: JWT secret key

### Production (.env.prod)
Copy `.env.prod.example` to `.env.prod` and update with secure values.

## Available Commands

### Using Make (Recommended)

```bash
make help          # Show all available commands
make build         # Build development images
make up            # Start development environment
make down          # Stop development environment
make logs          # Show logs
make shell         # Open shell in web container
make clean         # Clean up all containers and images
make prod-build    # Build production images
make prod-up       # Start production environment
make prod-down     # Stop production environment
```

### Using Docker Compose Directly

```bash
# Development
docker-compose build
docker-compose up -d
docker-compose down
docker-compose logs -f

# Production
docker-compose -f docker-compose.prod.yml build
docker-compose -f docker-compose.prod.yml up -d
docker-compose -f docker-compose.prod.yml down
```

## Database Operations

### Access Database Shell
```bash
make db-shell
# Or
docker-compose exec db psql -U postgres -d onchain_hub
```

### Backup Database
```bash
make db-backup
# Or
docker-compose exec db pg_dump -U postgres onchain_hub > backup.sql
```

### Restore Database
```bash
make db-restore FILE=backup.sql
# Or
docker-compose exec -T db psql -U postgres -d onchain_hub < backup.sql
```

## Development vs Production

### Development Features
- Hot reload enabled
- Volume mounting for live code changes
- Debug mode enabled
- Database port exposed
- Development dependencies included

### Production Features
- Multi-stage build for smaller images
- No hot reload (better performance)
- Non-root user for security
- Nginx reverse proxy
- Health checks
- No volume mounting
- Production-optimized settings

## Troubleshooting

### Common Issues

1. **Port already in use:**
   ```bash
   # Check what's using the port
   lsof -i :8000
   # Kill the process or change the port in docker-compose.yml
   ```

2. **Database connection issues:**
   ```bash
   # Check if database is healthy
   docker-compose ps
   # View database logs
   docker-compose logs db
   ```

3. **Permission issues:**
   ```bash
   # Reset file permissions
   sudo chown -R $USER:$USER .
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
docker-compose exec web python manage.py shell
```

## Security Considerations

### Production Security
- Change default passwords in `.env.prod`
- Use strong JWT secrets
- Configure SSL certificates for HTTPS
- Limit database access (no exposed ports)
- Use non-root user in containers
- Enable security headers in Nginx

### Network Security
- Services communicate through internal Docker network
- Only necessary ports are exposed
- Rate limiting configured in Nginx

## Performance Optimization

### Production Optimizations
- Multi-stage Docker builds
- Minimal base images (Alpine Linux)
- Multiple Uvicorn workers
- Nginx reverse proxy with caching
- Health checks for reliability

### Monitoring
- Health check endpoints configured
- Logs centralized through Docker
- Container resource limits can be added

## Next Steps

1. Configure SSL certificates for HTTPS
2. Set up log aggregation (ELK stack, etc.)
3. Add monitoring (Prometheus, Grafana)
4. Configure CI/CD pipeline
5. Set up backup automation
6. Add container orchestration (Kubernetes, Docker Swarm)
