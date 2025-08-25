# Production Deployment Guide

## Overview

This guide covers deploying the AI Agent LangGraph application to production environments. The application supports multiple deployment strategies including Docker, Kubernetes, and cloud platforms.

## Prerequisites

- Docker and Docker Compose installed
- OpenAI API key with sufficient credits
- Domain name (for production)
- SSL certificates (recommended)
- Monitoring and logging infrastructure

## Environment Configuration

### 1. Production Environment Variables

Create a `.env.production` file:

```bash
# Application Configuration
APP_ENV=production
APP_NAME=AI Agent LangGraph
APP_VERSION=1.0.0
DEBUG=false

# Server Configuration
HOST=0.0.0.0
PORT=8000
WORKERS=4

# OpenAI Configuration
OPENAI_API_KEY=your_production_api_key
OPENAI_MODEL=gpt-4o-mini
OPENAI_TEMPERATURE=0.7
OPENAI_MAX_TOKENS=4000

# Agent Configuration
MAX_AGENTS=100
AGENT_TIMEOUT=60

# Logging Configuration
LOG_LEVEL=WARNING
LOG_FORMAT=json

# Redis Configuration
REDIS_URL=redis://redis:6379
REDIS_TTL=3600

# Security Configuration
CORS_ORIGINS=["https://yourdomain.com", "https://api.yourdomain.com"]
API_KEY_HEADER=X-API-Key

# Monitoring Configuration
ENABLE_METRICS=true
METRICS_PORT=9090
```

### 2. Security Considerations

- Use strong, unique API keys
- Enable HTTPS with valid SSL certificates
- Configure proper CORS origins
- Implement rate limiting
- Use secure headers
- Regular security updates

## Docker Deployment

### 1. Production Docker Compose

Use the production docker-compose file:

```bash
docker-compose -f docker-compose.prod.yml up -d
```

### 2. Environment-Specific Configuration

```bash
# Set production environment
export APP_ENV=production

# Build and run
docker-compose -f docker-compose.prod.yml --env-file .env.production up -d
```

### 3. Resource Limits

The production compose file includes resource limits:

```yaml
deploy:
  resources:
    limits:
      memory: 2G
      cpus: '1.0'
    reservations:
      memory: 1G
      cpus: '0.5'
```

## Kubernetes Deployment

### 1. Create Namespace

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: ai-agent-langgraph
```

### 2. ConfigMap for Configuration

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: ai-agent-config
  namespace: ai-agent-langgraph
data:
  APP_ENV: "production"
  LOG_LEVEL: "WARNING"
  MAX_AGENTS: "100"
```

### 3. Secret for Sensitive Data

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: ai-agent-secrets
  namespace: ai-agent-langgraph
type: Opaque
data:
  OPENAI_API_KEY: <base64-encoded-api-key>
```

### 4. Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ai-agent-langgraph
  namespace: ai-agent-langgraph
spec:
  replicas: 3
  selector:
    matchLabels:
      app: ai-agent-langgraph
  template:
    metadata:
      labels:
        app: ai-agent-langgraph
    spec:
      containers:
      - name: app
        image: ai-agent-langgraph:latest
        ports:
        - containerPort: 8000
        envFrom:
        - configMapRef:
            name: ai-agent-config
        - secretRef:
            name: ai-agent-secrets
        resources:
          limits:
            memory: "2Gi"
            cpu: "1000m"
          requests:
            memory: "1Gi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
```

### 5. Service

```yaml
apiVersion: v1
kind: Service
metadata:
  name: ai-agent-service
  namespace: ai-agent-langgraph
spec:
  selector:
    app: ai-agent-langgraph
  ports:
  - port: 80
    targetPort: 8000
  type: ClusterIP
```

### 6. Ingress

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: ai-agent-ingress
  namespace: ai-agent-langgraph
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  tls:
  - hosts:
    - yourdomain.com
    secretName: ai-agent-tls
  rules:
  - host: yourdomain.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: ai-agent-service
            port:
              number: 80
```

## Cloud Platform Deployment

### AWS ECS/Fargate

1. **Create ECR Repository**
```bash
aws ecr create-repository --repository-name ai-agent-langgraph
```

2. **Build and Push Image**
```bash
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
docker build -t ai-agent-langgraph .
docker tag ai-agent-langgraph:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/ai-agent-langgraph:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/ai-agent-langgraph:latest
```

3. **ECS Task Definition**
```json
{
  "family": "ai-agent-langgraph",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "executionRoleArn": "arn:aws:iam::<account-id>:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "ai-agent-langgraph",
      "image": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/ai-agent-langgraph:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "APP_ENV",
          "value": "production"
        }
      ],
      "secrets": [
        {
          "name": "OPENAI_API_KEY",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:<account-id>:secret:openai-api-key"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/ai-agent-langgraph",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

### Google Cloud Run

1. **Build and Deploy**
```bash
gcloud builds submit --tag gcr.io/<project-id>/ai-agent-langgraph
gcloud run deploy ai-agent-langgraph \
  --image gcr.io/<project-id>/ai-agent-langgraph \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 1 \
  --set-env-vars APP_ENV=production
```

## Monitoring and Observability

### 1. Prometheus Configuration

```yaml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'ai-agent-langgraph'
    static_configs:
      - targets: ['app:8000']
    metrics_path: '/metrics'
    scrape_interval: 5s
```

### 2. Grafana Dashboard

Import the provided dashboard JSON or create custom dashboards for:
- Request rates and latency
- Agent creation metrics
- Error rates and types
- Resource utilization

### 3. Alerting

Set up alerts for:
- High error rates (>5%)
- High latency (>2s)
- Service unavailability
- Resource usage thresholds

## Scaling Strategies

### 1. Horizontal Scaling

- Use multiple application instances
- Load balancer for traffic distribution
- Stateless application design
- Shared Redis for session management

### 2. Vertical Scaling

- Increase CPU and memory limits
- Optimize application performance
- Database connection pooling
- Caching strategies

### 3. Auto-scaling

- Kubernetes HPA (Horizontal Pod Autoscaler)
- Cloud platform auto-scaling
- Based on CPU/memory usage
- Based on custom metrics

## Backup and Recovery

### 1. Data Backup

- Redis persistence configuration
- Agent code backups
- Configuration backups
- Log archiving

### 2. Disaster Recovery

- Multi-region deployment
- Backup restoration procedures
- Failover strategies
- Recovery time objectives (RTO)

## Security Hardening

### 1. Network Security

- VPC configuration
- Security groups/firewall rules
- Private subnets for databases
- VPN access for management

### 2. Application Security

- Input validation
- SQL injection prevention
- XSS protection
- CSRF protection
- Rate limiting

### 3. Access Control

- IAM roles and policies
- Service accounts
- API key management
- Audit logging

## Performance Optimization

### 1. Application Level

- Async/await patterns
- Connection pooling
- Caching strategies
- Database optimization

### 2. Infrastructure Level

- CDN for static content
- Load balancer optimization
- Database read replicas
- Redis clustering

## Maintenance and Updates

### 1. Rolling Updates

- Zero-downtime deployments
- Health check integration
- Rollback procedures
- Blue-green deployments

### 2. Monitoring During Updates

- Watch metrics during deployment
- Alert on deployment issues
- Performance impact assessment
- User experience monitoring

## Troubleshooting Production Issues

### 1. Common Issues

- High memory usage
- Slow response times
- Agent creation failures
- API rate limiting

### 2. Debugging Tools

- Application logs
- Metrics and dashboards
- Health check endpoints
- Performance profiling

### 3. Emergency Procedures

- Service rollback
- Traffic redirection
- Emergency maintenance mode
- Incident response plan

This deployment guide provides a comprehensive approach to running the AI Agent LangGraph application in production environments. Adapt the configurations based on your specific infrastructure and requirements.
