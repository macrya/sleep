# EAPH Cashflow System - Deployment Guide

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Local Development Setup](#local-development-setup)
3. [Production Deployment](#production-deployment)
4. [Docker Deployment](#docker-deployment)
5. [Kubernetes Deployment](#kubernetes-deployment)
6. [Environment Configuration](#environment-configuration)
7. [Database Setup](#database-setup)
8. [Monitoring Setup](#monitoring-setup)
9. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Software

- **Docker**: 20.10+
- **Docker Compose**: 2.0+
- **Python**: 3.11+
- **PostgreSQL**: 15+
- **Redis**: 7+
- **Git**: 2.0+

### Optional Software

- **Kubernetes**: 1.25+ (for production)
- **kubectl**: Latest version
- **Helm**: 3.0+ (for Kubernetes package management)

---

## Local Development Setup

### Quick Start

1. **Clone the repository**
```bash
git clone <repository-url>
cd sleep
```

2. **Run the setup script**
```bash
./infrastructure/scripts/setup.sh
```

This script will:
- Check prerequisites
- Create `.env` file from `.env.example`
- Create required directories
- Build Docker images
- Start all services
- Run database migrations

3. **Access the services**
- API Gateway: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- Grafana Dashboard: http://localhost:3000 (admin/admin)
- RabbitMQ Management: http://localhost:15672 (admin/admin123)

### Manual Setup

If you prefer manual setup:

1. **Copy environment file**
```bash
cp .env.example .env
```

2. **Edit .env file** with your configuration

3. **Start infrastructure services**
```bash
docker-compose up -d postgres redis rabbitmq
```

4. **Run database migrations**
```bash
docker-compose exec postgres psql -U cashflow_user -d cashflow_db -f /docker-entrypoint-initdb.d/001_initial_schema.sql
```

5. **Start all services**
```bash
docker-compose up -d
```

6. **View logs**
```bash
docker-compose logs -f
```

---

## Production Deployment

### Server Requirements

#### Minimum Specifications
- **CPU**: 4 cores
- **RAM**: 8 GB
- **Storage**: 50 GB SSD
- **OS**: Ubuntu 22.04 LTS or similar

#### Recommended Specifications
- **CPU**: 8 cores
- **RAM**: 16 GB
- **Storage**: 100 GB SSD
- **OS**: Ubuntu 22.04 LTS

### Security Checklist

Before deploying to production, ensure:

- [ ] Strong database passwords set
- [ ] JWT secret keys changed from defaults
- [ ] M-Pesa production credentials configured
- [ ] HTTPS/SSL certificates installed
- [ ] Firewall rules configured
- [ ] Environment variables secured
- [ ] Backup strategy in place
- [ ] Monitoring and alerting configured
- [ ] Rate limiting enabled
- [ ] CORS configured for production domains

### Production Deployment Steps

1. **Prepare the server**
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

2. **Clone repository**
```bash
git clone <repository-url> /opt/cashflow
cd /opt/cashflow
```

3. **Configure environment**
```bash
cp .env.example .env
nano .env  # Edit with production values
```

4. **Set up SSL/TLS**
```bash
# Using Let's Encrypt
sudo apt install certbot
sudo certbot certonly --standalone -d yourdomain.com
```

5. **Deploy services**
```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

6. **Configure reverse proxy (Nginx)**
```bash
sudo apt install nginx
sudo nano /etc/nginx/sites-available/cashflow
```

Example Nginx configuration:
```nginx
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

7. **Enable and start Nginx**
```bash
sudo ln -s /etc/nginx/sites-available/cashflow /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## Docker Deployment

### Build Custom Images

```bash
# Build all services
docker-compose build

# Build specific service
docker-compose build api-gateway

# Build without cache
docker-compose build --no-cache
```

### Manage Services

```bash
# Start all services
docker-compose up -d

# Start specific service
docker-compose up -d api-gateway

# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v

# Restart service
docker-compose restart api-gateway

# View logs
docker-compose logs -f api-gateway

# Execute command in container
docker-compose exec api-gateway bash
```

### Scale Services

```bash
# Scale specific service
docker-compose up -d --scale transactions-service=3

# Scale multiple services
docker-compose up -d --scale api-gateway=2 --scale mpesa-service=2
```

---

## Kubernetes Deployment

### Prerequisites

- Kubernetes cluster (1.25+)
- kubectl configured
- Helm 3.0+

### Deployment Steps

1. **Create namespace**
```bash
kubectl create namespace cashflow-prod
```

2. **Create secrets**
```bash
kubectl create secret generic db-secrets \
  --from-literal=database=cashflow_db \
  --from-literal=username=cashflow_user \
  --from-literal=password=<strong-password> \
  --from-literal=connection-string=postgresql://cashflow_user:<password>@postgres:5432/cashflow_db \
  -n cashflow-prod

kubectl create secret generic mpesa-secrets \
  --from-literal=consumer-key=<key> \
  --from-literal=consumer-secret=<secret> \
  --from-literal=passkey=<passkey> \
  -n cashflow-prod
```

3. **Deploy infrastructure**
```bash
kubectl apply -f infrastructure/kubernetes/ -n cashflow-prod
```

4. **Verify deployment**
```bash
kubectl get pods -n cashflow-prod
kubectl get services -n cashflow-prod
kubectl get ingress -n cashflow-prod
```

5. **Access services**
```bash
# Port forward for testing
kubectl port-forward service/api-gateway 8000:8000 -n cashflow-prod
```

### Update Deployment

```bash
# Update image
kubectl set image deployment/api-gateway api-gateway=eaph/api-gateway:v2 -n cashflow-prod

# Rollback
kubectl rollout undo deployment/api-gateway -n cashflow-prod

# Check rollout status
kubectl rollout status deployment/api-gateway -n cashflow-prod
```

---

## Environment Configuration

### Required Environment Variables

#### Database
```bash
DATABASE_URL=postgresql://user:password@localhost:5432/cashflow_db
DATABASE_POOL_SIZE=20
```

#### Redis
```bash
REDIS_URL=redis://:password@localhost:6379/0
```

#### JWT
```bash
JWT_SECRET_KEY=<generate-strong-random-key>
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

#### M-Pesa (Production)
```bash
MPESA_ENVIRONMENT=production
MPESA_CONSUMER_KEY=<your-key>
MPESA_CONSUMER_SECRET=<your-secret>
MPESA_PASSKEY=<your-passkey>
MPESA_SHORTCODE=<your-shortcode>
BASE_URL=https://yourdomain.com
```

### Generate Strong Secrets

```bash
# Generate JWT secret
openssl rand -hex 32

# Generate encryption key
openssl rand -base64 32
```

---

## Database Setup

### Initial Setup

```bash
# Access PostgreSQL
docker-compose exec postgres psql -U cashflow_user -d cashflow_db

# Run schema
\i /docker-entrypoint-initdb.d/001_initial_schema.sql
```

### Backup & Restore

#### Backup
```bash
# Backup database
docker-compose exec postgres pg_dump -U cashflow_user cashflow_db > backup.sql

# Backup with timestamp
docker-compose exec postgres pg_dump -U cashflow_user cashflow_db > backup_$(date +%Y%m%d_%H%M%S).sql
```

#### Restore
```bash
# Restore database
docker-compose exec -T postgres psql -U cashflow_user cashflow_db < backup.sql
```

### Automated Backups

Add to crontab:
```bash
# Daily backup at 2 AM
0 2 * * * /opt/cashflow/infrastructure/scripts/backup-db.sh
```

---

## Monitoring Setup

### Prometheus

Access: http://localhost:9090

Configuration: `infrastructure/monitoring/prometheus.yml`

### Grafana

Access: http://localhost:3000
Default credentials: admin/admin

#### Import Dashboards

1. Go to Dashboards → Import
2. Upload JSON files from `infrastructure/monitoring/grafana/dashboards/`

### Alerting

Configure alerts in `infrastructure/monitoring/alerting/`

### Logs

View aggregated logs:
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api-gateway

# Last 100 lines
docker-compose logs --tail=100 api-gateway
```

---

## Troubleshooting

### Common Issues

#### 1. Database Connection Error

**Symptom**: Services can't connect to database

**Solution**:
```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# Check logs
docker-compose logs postgres

# Restart database
docker-compose restart postgres
```

#### 2. Redis Connection Error

**Symptom**: Cache operations failing

**Solution**:
```bash
# Test Redis connection
docker-compose exec redis redis-cli ping

# Check Redis logs
docker-compose logs redis
```

#### 3. M-Pesa Callback Not Working

**Symptom**: Payments initiated but callbacks not received

**Solution**:
- Ensure callback URL is publicly accessible (use ngrok for testing)
- Check M-Pesa service logs
- Verify IP whitelisting
- Check callback URL registration

#### 4. Service Won't Start

**Symptom**: Service crashes on startup

**Solution**:
```bash
# Check logs for errors
docker-compose logs [service-name]

# Rebuild image
docker-compose build --no-cache [service-name]

# Check environment variables
docker-compose config
```

### Health Checks

```bash
# Check all services health
curl http://localhost:8000/health
curl http://localhost:8001/health
curl http://localhost:8002/health
curl http://localhost:8003/health
curl http://localhost:8004/health
curl http://localhost:8005/health
curl http://localhost:8006/health
```

### Performance Tuning

#### Database
```sql
-- Check slow queries
SELECT * FROM pg_stat_statements ORDER BY total_time DESC LIMIT 10;

-- Analyze and vacuum
VACUUM ANALYZE;
```

#### Redis
```bash
# Check memory usage
docker-compose exec redis redis-cli info memory

# Check connected clients
docker-compose exec redis redis-cli client list
```

---

## Support

For issues and questions:
- GitHub Issues: <repository-url>/issues
- Email: support@eaph.co.ke
- Documentation: See `docs/` folder

---

**Last Updated**: December 2024
