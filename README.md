# EAPH Cashflow & Expenditure Analysis System

A comprehensive microservices-based platform for business expenditure tracking, cashflow analysis, and M-Pesa payment integration.

## 🏗️ Architecture Overview

This system implements a complete microservices architecture with the following key components:

### Core Services

1. **API Gateway** (Port 8000) - Single entry point, authentication, rate limiting
2. **Transactions Service** (Port 8001) - Transaction CRUD, categorization, reconciliation
3. **Analytics Service** (Port 8002) - Cashflow analysis, trends, forecasting
4. **Reports Service** (Port 8003) - Financial reports, PDF/Excel generation
5. **M-Pesa Service** (Port 8004) - M-Pesa integration (STK Push, C2B, B2C, B2B)
6. **Notifications Service** (Port 8005) - Email, SMS, push notifications
7. **Budget Service** (Port 8006) - Budget management and tracking

### Infrastructure Components

- **Database**: PostgreSQL 15 (with read replicas)
- **Cache**: Redis 7
- **Message Queue**: RabbitMQ
- **API Documentation**: OpenAPI/Swagger
- **Monitoring**: Prometheus + Grafana
- **Logging**: ELK Stack

## 📁 Project Structure

```
├── services/                      # Microservices
│   ├── api-gateway/              # API Gateway service
│   ├── transactions-service/     # Transactions management
│   ├── analytics-service/        # Analytics and insights
│   ├── reports-service/          # Report generation
│   ├── mpesa-service/            # M-Pesa integration
│   ├── notifications-service/    # Multi-channel notifications
│   └── budget-service/           # Budget management
├── database/                      # Database assets
│   ├── migrations/               # SQL migration scripts
│   └── schemas/                  # Database schema definitions
├── infrastructure/                # Infrastructure as Code
│   ├── docker/                   # Docker configurations
│   ├── kubernetes/               # K8s manifests
│   ├── monitoring/               # Monitoring configs
│   └── scripts/                  # Deployment scripts
├── shared/                        # Shared code
│   ├── models/                   # Common data models
│   ├── utils/                    # Utility functions
│   └── config/                   # Shared configurations
└── docs/                          # Documentation
```

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.11+
- PostgreSQL 15
- Redis 7
- Node.js 18+ (for some services)

### Local Development Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd sleep
```

2. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. **Start infrastructure services**
```bash
docker-compose up -d postgres redis rabbitmq
```

4. **Run database migrations**
```bash
./infrastructure/scripts/run-migrations.sh
```

5. **Start all services**
```bash
docker-compose up
```

6. **Access the services**
- API Gateway: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- RabbitMQ Management: http://localhost:15672
- Grafana: http://localhost:3000

## 🔧 Configuration

### Environment Variables

All services use environment variables for configuration. See `.env.example` for a complete list.

Key configurations:
- **Database**: `DATABASE_URL`
- **Redis**: `REDIS_URL`
- **M-Pesa**: `MPESA_CONSUMER_KEY`, `MPESA_CONSUMER_SECRET`, etc.
- **JWT**: `JWT_SECRET_KEY`
- **SMTP**: `SMTP_HOST`, `SMTP_USERNAME`, `SMTP_PASSWORD`

### M-Pesa Configuration

To integrate with M-Pesa:

1. Register your application at [Safaricom Developer Portal](https://developer.safaricom.co.ke/)
2. Get your Consumer Key and Consumer Secret
3. Configure your shortcode and passkey
4. Set up callback URLs (must be publicly accessible HTTPS endpoints)
5. Update `.env` with your credentials

## 📊 Database Schema

The system uses PostgreSQL with the following main tables:

- `users` - User accounts
- `businesses` - Business/organization profiles
- `transactions` - Financial transactions
- `categories` - Transaction categories
- `mpesa_stk_requests` - STK Push payment requests
- `mpesa_c2b_payments` - C2B PayBill/Till payments
- `mpesa_b2c_requests` - B2C disbursements
- `budgets` - Budget definitions
- `notifications` - Notification queue

See `database/schemas/` for complete schema definitions.

## 🔌 API Documentation

Once the services are running, access interactive API documentation:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- OpenAPI Spec: `http://localhost:8000/openapi.json`

### Key Endpoints

#### Authentication
```
POST /api/v1/auth/register
POST /api/v1/auth/login
POST /api/v1/auth/refresh
```

#### Transactions
```
POST   /api/v1/transactions
GET    /api/v1/transactions
GET    /api/v1/transactions/{id}
PUT    /api/v1/transactions/{id}
DELETE /api/v1/transactions/{id}
```

#### M-Pesa
```
POST /api/v1/mpesa/stk-push
POST /api/v1/mpesa/stk-push/query
POST /api/v1/mpesa/c2b/callback
POST /api/v1/mpesa/b2c/payment
```

#### Analytics
```
GET /api/v1/analytics/dashboard
GET /api/v1/analytics/cashflow
GET /api/v1/analytics/expenditure
```

## 🧪 Testing

Run tests for all services:

```bash
# Run all tests
./infrastructure/scripts/run-tests.sh

# Run tests for specific service
cd services/transactions-service
pytest tests/
```

## 📦 Deployment

### Docker Compose (Development/Staging)

```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### Kubernetes (Production)

```bash
# Apply configurations
kubectl apply -f infrastructure/kubernetes/

# Check deployment status
kubectl get pods -n cashflow-prod
```

### Cloud Deployment

See `docs/deployment/` for detailed deployment guides for:
- AWS (ECS/EKS)
- Google Cloud (GKE)
- DigitalOcean
- Azure

## 🔐 Security

- All API endpoints require authentication (JWT tokens)
- M-Pesa callbacks validate IP whitelisting and signatures
- Sensitive data encrypted at rest
- HTTPS required for all production endpoints
- Rate limiting on all public endpoints
- Regular security audits and dependency updates

## 📈 Monitoring & Observability

### Metrics

- Prometheus scrapes metrics from all services
- Grafana dashboards for visualization
- Custom business metrics tracked

### Logging

- Centralized logging with ELK stack
- Structured JSON logs
- Log retention: 30 days (application), 7 years (audit)

### Alerts

- PagerDuty integration for critical alerts
- Slack notifications for warnings
- Email alerts for daily summaries

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

[Specify your license]

## 📞 Support

For support:
- Email: support@eaph.co.ke
- Documentation: See `docs/` folder
- Issues: Use GitHub Issues

## 🗺️ Roadmap

### Phase 1: Foundation ✅
- Core microservices
- Database setup
- Basic authentication

### Phase 2: M-Pesa Integration 🚧
- STK Push
- C2B payments
- B2C disbursements
- Reconciliation

### Phase 3: Analytics & Reports 📋
- Real-time analytics
- PDF/Excel reports
- Scheduled reports

### Phase 4: Advanced Features 📋
- Budget management
- Multi-channel notifications
- Forecasting & ML
- Mobile apps

## 🙏 Acknowledgments

- Safaricom for M-Pesa API
- FastAPI framework
- PostgreSQL community
- All open-source contributors

---

**Built with ❤️ by EAPH Technical Team**
