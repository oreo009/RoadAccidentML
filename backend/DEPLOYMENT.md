# Backend Deployment Guide

## Development vs. Production

### Development
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 5000
```
- Auto-reload on code changes
- Debug mode enabled
- Not optimized for performance
- Uses SQLite database

### Production
- Multiple worker processes
- Reverse proxy (Nginx)
- SSL/TLS encryption
- PostgreSQL database
- Redis caching
- Structured logging with log rotation

---

## Deployment Options

## Option 1: Docker (Recommended)

### Create Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create necessary directories
RUN mkdir -p logs data models

# Expose port
EXPOSE 5000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:5000/api/v1/health')"

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "5000"]
```

### Create docker-compose.yml

```yaml
version: '3.8'

services:
  backend:
    build: .
    ports:
      - "5000:5000"
    environment:
      - DATABASE_URL=postgresql://user:password@db:5432/accident_db
      - REDIS_URL=redis://redis:6379/0
      - LOG_LEVEL=INFO
    depends_on:
      - db
      - redis
    volumes:
      - ./logs:/app/logs
      - ./models:/app/models
    restart: unless-stopped

  db:
    image: postgres:15
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=accident_db
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    restart: unless-stopped

volumes:
  postgres_data:
```

### Build and Run

```bash
# Build image
docker build -t accident-risk-api:latest .

# Run container
docker run -d \
  --name accident-api \
  -p 5000:5000 \
  -e DATABASE_URL=postgresql://user:password@localhost:5432/accident_db \
  -e REDIS_URL=redis://localhost:6379/0 \
  accident-risk-api:latest

# Or use docker-compose
docker-compose up -d
```

---

## Option 2: Linux Server (Ubuntu 22.04)

### 1. Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install -y python3.11 python3.11-venv python3-pip \
  nginx supervisor redis-server postgresql-15

# Create app user
sudo useradd -m -s /bin/bash accident-api
sudo su - accident-api
```

### 2. Clone Repository

```bash
git clone https://github.com/your-repo/accident-risk-ai.git
cd accident-risk-ai/backend
```

### 3. Setup Virtual Environment

```bash
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
cp .env.example .env
nano .env
```

Edit `.env`:
```env
DATABASE_URL=postgresql://app_user:password@localhost:5432/accident_db
REDIS_URL=redis://localhost:6379/0
LOG_LEVEL=INFO
LOG_FILE=/var/log/accident-api/app.log
```

### 5. Create SystemD Service

```bash
sudo nano /etc/systemd/system/accident-api.service
```

```ini
[Unit]
Description=Accident Risk API
After=network.target postgresql.service redis.service

[Service]
User=accident-api
WorkingDirectory=/home/accident-api/accident-risk-ai/backend
ExecStart=/home/accident-api/accident-risk-ai/backend/venv/bin/gunicorn \
  -w 4 \
  -k uvicorn.workers.UvicornWorker \
  -b 0.0.0.0:8000 \
  app.main:app

Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

### 6. Setup Gunicorn

```bash
pip install gunicorn
```

### 7. Configure Nginx

```bash
sudo nano /etc/nginx/sites-available/accident-api
```

```nginx
upstream accident_api {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name api.yourdomain.com;

    client_max_body_size 10M;

    location / {
        proxy_pass http://accident_api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
    }

    # Cache static paths
    location ~* \.(jpg|jpeg|png|gif|ico|css|js)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

### 8. Enable and Start Services

```bash
# Enable Nginx site
sudo ln -s /etc/nginx/sites-available/accident-api /etc/nginx/sites-enabled/

# Test Nginx config
sudo nginx -t

# Enable and start services
sudo systemctl start postgresql
sudo systemctl start redis-server
sudo systemctl daemon-reload
sudo systemctl enable accident-api
sudo systemctl start accident-api
sudo systemctl restart nginx

# Check status
sudo systemctl status accident-api
```

### 9. Setup HTTPS with Let's Encrypt

```bash
# Install Certbot
sudo apt install -y certbot python3-certbot-nginx

# Get certificate
sudo certbot certonly --nginx -d api.yourdomain.com

# Auto-renewal
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer
```

Update Nginx config to use HTTPS:

```nginx
server {
    listen 80;
    server_name api.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/api.yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.yourdomain.com/privkey.pem;

    # ... rest of config
}
```

---

## Option 3: AWS Deployment

### Using AWS Elastic Container Service (ECS)

1. **Create ECR Repository**
```bash
aws ecr create-repository --repository-name accident-risk-api
```

2. **Build and Push Docker Image**
```bash
docker build -t accident-risk-api:latest .
docker tag accident-risk-api:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/accident-risk-api:latest
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/accident-risk-api:latest
```

3. **Create RDS PostgreSQL Database**
```
- Instance type: db.t3.micro
- Engine: PostgreSQL 15
- Allocated storage: 20GB
- Multi-AZ: Yes (for production)
- Backup retention: 7 days
```

4. **Create ElastiCache Redis**
```
- Node type: cache.t3.micro
- Engine: Redis 7
- Number of cache nodes: 1 (scale to 3 for HA)
```

5. **Create ECS Cluster and Task Definition**
```json
{
  "family": "accident-risk-api",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "256",
  "memory": "512",
  "containerDefinitions": [
    {
      "name": "accident-api",
      "image": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/accident-risk-api:latest",
      "portMappings": [
        {
          "containerPort": 5000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "DATABASE_URL",
          "value": "postgresql://user:password@rds-endpoint:5432/accident_db"
        },
        {
          "name": "REDIS_URL",
          "value": "redis://redis-endpoint:6379/0"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/accident-risk-api",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

6. **Create Load Balancer**
- Application Load Balancer (ALB)
- Target group pointing to ECS service
- Health check: `/api/v1/health`

---

## Option 4: Heroku Deployment

### Prerequisites
- Heroku CLI installed
- Git repository initialized

### Steps

1. **Create Procfile**
```
web: gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app
```

2. **Create Runtime File** (if needed)
```
python-3.11.0
```

3. **Login to Heroku**
```bash
heroku login
```

4. **Create App**
```bash
heroku create accident-risk-api
```

5. **Add PostgreSQL Add-on**
```bash
heroku addons:create heroku-postgresql:hobby-dev
```

6. **Add Redis Add-on**
```bash
heroku addons:create heroku-redis:premium-0
```

7. **Set Environment Variables**
```bash
heroku config:set LOG_LEVEL=INFO
```

8. **Deploy**
```bash
git push heroku main
```

9. **Check Logs**
```bash
heroku logs --tail
```

---

## Performance Optimization

### Database
- Use PostgreSQL (better than SQLite)
- Add indexes on frequently queried columns
- Enable connection pooling
- Regular VACUUM and ANALYZE

### Caching
- Enable Redis for prediction caching
- Cache hot endpoints (insights, trends)
- Set appropriate TTL values
- Monitor cache hit ratio

### API
- Use multiple Gunicorn workers (4-8 based on CPU cores)
- Enable gzip compression
- Set proper headers (Cache-Control, ETag)
- Implement rate limiting

### Monitoring
- Setup CloudWatch (AWS) or similar
- Use APM tools (DataDog, New Relic)
- Monitor database performance
- Track API response times

### Example Gunicorn Command
```bash
gunicorn \
  -w 8 \
  -k uvicorn.workers.UvicornWorker \
  --worker-class uvicorn.workers.UvicornWorker \
  --max-requests 1000 \
  --max-requests-jitter 100 \
  --timeout 30 \
  --access-logfile - \
  --error-logfile - \
  app.main:app
```

---

## Monitoring & Logging

### Log Management
```bash
# Setup log rotation
sudo nano /etc/logrotate.d/accident-api
```

```
/var/log/accident-api/*.log {
    daily
    rotate 14
    compress
    delaycompress
    notifempty
    missingok
    create 0640 accident-api accident-api
    sharedscripts
    postrotate
        systemctl restart accident-api
    endscript
}
```

### Health Checks
```bash
# Periodic health check
*/5 * * * * curl -s http://localhost:5000/api/v1/health || systemctl restart accident-api
```

### Metrics Collection
- CPU usage
- Memory usage
- Database connection pool
- Cache hit ratio
- API response time (p50, p95, p99)
- Error rate

---

## Security Checklist

- [ ] HTTPS/TLS enabled
- [ ] SQL injection protected (using SQLAlchemy)
- [ ] API key authentication implemented
- [ ] Rate limiting configured
- [ ] CORS properly configured
- [ ] Environment variables secured (not in code)
- [ ] Database credentials in secrets manager
- [ ] Redis requires authentication
- [ ] Firewall rules configured
- [ ] Regular security patches
- [ ] DDoS protection (CloudFlare, AWS Shield)
- [ ] WAF rules configured

---

## Backup Strategy

### Database
```bash
# Daily backup
pg_dump postgres://user:password@host:5432/accident_db | gzip > backup_$(date +%Y%m%d).sql.gz

# Upload to S3
aws s3 cp backup_*.sql.gz s3://my-backups/
```

### Application Data
- Use database transactions
- Regular VACUUM maintenance
- Monitor backup completion

### Recovery Test
- Monthly restore from backup
- Verify data integrity
- Document recovery time

---

## Scaling Considerations

### Vertical Scaling
- Increase Gunicorn workers
- Increase machine RAM
- Use faster CPU

### Horizontal Scaling
```yaml
# docker-compose-scale.yml
services:
  backend-1:
    image: accident-risk-api:latest
    ports:
      - "5001:5000"
  
  backend-2:
    image: accident-risk-api:latest
    ports:
      - "5002:5000"
  
  backend-3:
    image: accident-risk-api:latest
    ports:
      - "5003:5000"
  
  nginx:
    image: nginx:latest
    ports:
      - "5000:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
    depends_on:
      - backend-1
      - backend-2
      - backend-3
```

### Load Balancing
- Round-robin (Nginx, HAProxy, ALB)
- Least connections
- IP hash (for session consistency)
- Health check configured

---

## Maintenance

### Regular Tasks
- Monitor logs daily
- Check health endpoint hourly
- Database maintenance (VACUUM, ANALYZE) weekly
- Security updates monthly
- Performance review monthly

### Troubleshooting
```bash
# Check service status
systemctl status accident-api

# View logs
journalctl -u accident-api -n 100 -f

# Restart service
sudo systemctl restart accident-api

# Database connection test
psql -h localhost -U user -d accident_db -c "SELECT 1"

# Redis connection test
redis-cli ping
```

---

## Disaster Recovery

### RTO/RPO Goals
- RTO (Recovery Time Objective): < 15 minutes
- RPO (Recovery Point Objective): < 1 hour

### Backup Locations
- Primary: Local disk
- Secondary: Cloud storage (S3)
- Tertiary: Different region (for DR)

### Test Schedule
- Backup verification: Daily
- Restore test: Monthly
- Full DR test: Quarterly

---

**Last Updated**: 2024-01-15  
**Status**: Production Ready ✅
