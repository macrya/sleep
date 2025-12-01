#!/bin/bash

# =============================================================================
# EAPH Cashflow System - Setup Script
# =============================================================================
# This script sets up the development environment for the cashflow system
# =============================================================================

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Functions
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is installed
check_docker() {
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    log_info "Docker is installed: $(docker --version)"
}

# Check if Docker Compose is installed
check_docker_compose() {
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    log_info "Docker Compose is installed: $(docker-compose --version)"
}

# Create .env file if it doesn't exist
setup_env() {
    if [ ! -f .env ]; then
        log_info "Creating .env file from .env.example..."
        cp .env.example .env
        log_warn "Please edit .env file with your configuration before starting services"
    else
        log_info ".env file already exists"
    fi
}

# Create required directories
create_directories() {
    log_info "Creating required directories..."
    mkdir -p logs
    mkdir -p data/postgres
    mkdir -p data/redis
    mkdir -p data/reports
    mkdir -p data/uploads
    log_info "Directories created successfully"
}

# Build Docker images
build_images() {
    log_info "Building Docker images..."
    docker-compose build
    log_info "Docker images built successfully"
}

# Start infrastructure services (database, cache, message queue)
start_infrastructure() {
    log_info "Starting infrastructure services..."
    docker-compose up -d postgres redis rabbitmq
    log_info "Waiting for services to be healthy..."
    sleep 10
    log_info "Infrastructure services started"
}

# Run database migrations
run_migrations() {
    log_info "Running database migrations..."
    docker-compose exec -T postgres psql -U cashflow_user -d cashflow_db -f /docker-entrypoint-initdb.d/001_initial_schema.sql || true
    log_info "Database migrations completed"
}

# Start all services
start_all_services() {
    log_info "Starting all services..."
    docker-compose up -d
    log_info "All services started"
}

# Display service status
show_status() {
    log_info "Service Status:"
    docker-compose ps
}

# Display access information
show_access_info() {
    echo ""
    log_info "==================================================================="
    log_info "EAPH Cashflow System is now running!"
    log_info "==================================================================="
    echo ""
    log_info "Service URLs:"
    echo "  - API Gateway:      http://localhost:8000"
    echo "  - API Documentation: http://localhost:8000/docs"
    echo "  - Transactions:     http://localhost:8001"
    echo "  - Analytics:        http://localhost:8002"
    echo "  - Reports:          http://localhost:8003"
    echo "  - M-Pesa:           http://localhost:8004"
    echo "  - Notifications:    http://localhost:8005"
    echo "  - Budgets:          http://localhost:8006"
    echo ""
    log_info "Management Interfaces:"
    echo "  - RabbitMQ:         http://localhost:15672 (admin/admin123)"
    echo "  - Grafana:          http://localhost:3000 (admin/admin)"
    echo "  - Prometheus:       http://localhost:9090"
    echo ""
    log_info "Database:"
    echo "  - PostgreSQL:       localhost:5432"
    echo "  - Database:         cashflow_db"
    echo "  - Username:         cashflow_user"
    echo "  - Password:         cashflow_pass"
    echo ""
    log_info "Cache:"
    echo "  - Redis:            localhost:6379"
    echo ""
    log_info "==================================================================="
    echo ""
    log_info "Useful commands:"
    echo "  - View logs:        docker-compose logs -f [service-name]"
    echo "  - Stop services:    docker-compose down"
    echo "  - Restart service:  docker-compose restart [service-name]"
    echo "  - Clean everything: docker-compose down -v"
    echo ""
}

# Main execution
main() {
    log_info "Starting EAPH Cashflow System Setup..."
    echo ""

    # Check prerequisites
    check_docker
    check_docker_compose

    # Setup environment
    setup_env
    create_directories

    # Build and start services
    build_images
    start_infrastructure
    run_migrations
    start_all_services

    # Wait for services to be ready
    log_info "Waiting for services to be ready..."
    sleep 15

    # Show status and access info
    show_status
    show_access_info

    log_info "Setup completed successfully!"
}

# Run main function
main
