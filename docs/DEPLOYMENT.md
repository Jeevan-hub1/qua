# Q-FRAG Deployment Guide

## Overview

This guide covers deploying the Q-FRAG quantum fragility simulator to production environments. The system uses a serverless architecture with separate deployments for frontend and backend.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         Users                                │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    CloudFlare CDN                            │
│                  (Optional caching)                          │
└────────────────────────┬────────────────────────────────────┘
                         │
         ┌───────────────┴───────────────┐
         │                               │
         ▼                               ▼
┌──────────────────┐           ┌──────────────────┐
│  Vercel/Netlify  │           │   AWS Lambda     │
│   (Frontend)     │◄─────────►│   (Backend)      │
│  Static Hosting  │   HTTPS   │   API Gateway    │
└──────────────────┘           └──────────────────┘
```

## Prerequisites

### Required Accounts

1. **AWS Account** (for backend deployment)
   - IAM user with Lambda and API Gateway permissions
   - Access key and secret key

2. **Vercel Account** (for frontend deployment)
   - Free tier is sufficient
   - Vercel CLI token

3. **GitHub Account** (for CI/CD)
   - Repository with Actions enabled
   - Secrets configured

### Required Tools

```bash
# Node.js and npm
node --version  # Should be 16+
npm --version

# Python
python --version  # Should be 3.9+

# Serverless Framework
npm install -g serverless

# Vercel CLI
npm install -g vercel

# AWS CLI (optional but recommended)
aws --version
```

## Backend Deployment

### Option 1: AWS Lambda (Recommended)

#### 1. Install Serverless Framework

```bash
npm install -g serverless
cd backend
npm install --save-dev serverless-wsgi serverless-python-requirements
```

#### 2. Configure AWS Credentials

```bash
# Configure AWS CLI
aws configure

# Or set environment variables
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-east-1
```

#### 3. Deploy to Development

```bash
cd backend
serverless deploy --stage dev
```

#### 4. Deploy to Production

```bash
cd backend
serverless deploy --stage production
```

#### 5. Get API Endpoint

```bash
serverless info --stage production
```

Output will include:
```
endpoints:
  ANY - https://abc123.execute-api.us-east-1.amazonaws.com/production/{proxy+}
```

### Option 2: Google Cloud Functions

#### 1. Install Google Cloud SDK

```bash
# Follow instructions at https://cloud.google.com/sdk/docs/install
gcloud init
```

#### 2. Deploy Function

```bash
cd backend
gcloud functions deploy qfrag-api \
  --runtime python39 \
  --trigger-http \
  --allow-unauthenticated \
  --entry-point app \
  --region us-central1 \
  --memory 512MB \
  --timeout 30s
```

### Option 3: Traditional Server (Gunicorn)

#### 1. Install Gunicorn

```bash
cd backend
pip install gunicorn
```

#### 2. Run with Gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

#### 3. Use Nginx as Reverse Proxy

```nginx
# /etc/nginx/sites-available/qfrag
server {
    listen 80;
    server_name api.qfrag.example.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## Frontend Deployment

### Option 1: Vercel (Recommended)

#### 1. Install Vercel CLI

```bash
npm install -g vercel
```

#### 2. Login to Vercel

```bash
vercel login
```

#### 3. Deploy to Development

```bash
cd frontend
vercel
```

#### 4. Deploy to Production

```bash
cd frontend
vercel --prod
```

#### 5. Set Environment Variables

```bash
vercel env add VITE_API_BASE_URL production
# Enter: https://your-api-endpoint.com
```

### Option 2: Netlify

#### 1. Install Netlify CLI

```bash
npm install -g netlify-cli
```

#### 2. Login to Netlify

```bash
netlify login
```

#### 3. Build and Deploy

```bash
cd frontend
npm run build
netlify deploy --prod --dir=dist
```

### Option 3: AWS S3 + CloudFront

#### 1. Create S3 Bucket

```bash
aws s3 mb s3://qfrag-frontend
aws s3 website s3://qfrag-frontend --index-document index.html
```

#### 2. Build Frontend

```bash
cd frontend
npm run build
```

#### 3. Upload to S3

```bash
aws s3 sync dist/ s3://qfrag-frontend --delete
```

#### 4. Create CloudFront Distribution

```bash
# Use AWS Console or CLI to create CloudFront distribution
# pointing to S3 bucket
```

## Environment Configuration

### Backend Environment Variables

Create `.env` file in backend directory:

```bash
# Production
FLASK_ENV=production
FLASK_DEBUG=False
CORS_ORIGINS=https://qfrag.example.com
RATE_LIMIT=100
CACHE_SIZE=1000
LOG_LEVEL=INFO

# Staging
# FLASK_ENV=staging
# CORS_ORIGINS=https://staging.qfrag.example.com
```

### Frontend Environment Variables

Create `.env.production` file in frontend directory:

```bash
VITE_API_BASE_URL=https://api.qfrag.example.com
VITE_ENABLE_ANALYTICS=true
```

## CI/CD Setup

### GitHub Actions

The repository includes a complete CI/CD pipeline in `.github/workflows/ci-cd.yml`.

#### 1. Configure GitHub Secrets

Go to repository Settings → Secrets and add:

```
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
VERCEL_TOKEN=your_vercel_token
```

#### 2. Enable GitHub Actions

- Go to repository Settings → Actions
- Enable "Allow all actions"

#### 3. Push to Trigger Deployment

```bash
# Deploy to staging
git push origin develop

# Deploy to production
git push origin main
```

### Manual Deployment

If you prefer manual deployment:

```bash
# Backend
cd backend
serverless deploy --stage production

# Frontend
cd frontend
vercel --prod
```

## Post-Deployment

### 1. Verify Backend

```bash
curl https://your-api-endpoint.com/api/state/initialize \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{"state_type": "|0>"}'
```

Expected response:
```json
{
  "state": {
    "alpha": {"real": 1.0, "imag": 0.0},
    "beta": {"real": 0.0, "imag": 0.0},
    "coherence": 1.0,
    "timestamp": 0.0
  },
  "bloch_coords": {"x": 0.0, "y": 0.0, "z": 1.0}
}
```

### 2. Verify Frontend

Open browser and navigate to your frontend URL:
- Check that Bloch sphere renders
- Test state preparation
- Test simulation controls
- Verify API communication

### 3. Run Smoke Tests

```bash
# Backend smoke tests
cd backend
pytest tests/test_performance.py -v

# Frontend smoke tests
cd frontend
npm run test:e2e
```

## Monitoring and Logging

### Backend Monitoring

#### AWS CloudWatch (for Lambda)

```bash
# View logs
aws logs tail /aws/lambda/qfrag-backend-production-api --follow

# View metrics
aws cloudwatch get-metric-statistics \
  --namespace AWS/Lambda \
  --metric-name Invocations \
  --dimensions Name=FunctionName,Value=qfrag-backend-production-api \
  --start-time 2024-01-01T00:00:00Z \
  --end-time 2024-01-02T00:00:00Z \
  --period 3600 \
  --statistics Sum
```

#### Application Logging

Add logging to your application:

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.route('/api/state/evolve', methods=['POST'])
def evolve_state():
    logger.info(f"Evolve request received")
    # ... rest of code
```

### Frontend Monitoring

#### Vercel Analytics

Enable in Vercel dashboard:
- Go to your project
- Navigate to Analytics tab
- Enable Web Analytics

#### Error Tracking

Add Sentry or similar:

```typescript
// src/main.tsx
import * as Sentry from "@sentry/react";

Sentry.init({
  dsn: "your-sentry-dsn",
  environment: import.meta.env.MODE,
  tracesSampleRate: 1.0,
});
```

## Scaling Considerations

### Backend Scaling

#### AWS Lambda Auto-Scaling

Lambda automatically scales based on request volume. Configure:

```yaml
# serverless.yml
provider:
  memorySize: 512
  timeout: 30
  reservedConcurrency: 100  # Limit concurrent executions
```

#### API Gateway Rate Limiting

```yaml
# serverless.yml
functions:
  api:
    events:
      - http:
          throttling:
            maxRequestsPerSecond: 100
            maxConcurrentRequests: 50
```

### Frontend Scaling

#### CDN Caching

Configure CloudFlare or CloudFront:
- Cache static assets (JS, CSS, images)
- Set appropriate cache headers
- Enable gzip compression

#### Asset Optimization

```bash
# Optimize images
npm install -D vite-plugin-imagemin

# Enable in vite.config.ts
import viteImagemin from 'vite-plugin-imagemin'

export default {
  plugins: [
    viteImagemin({
      gifsicle: { optimizationLevel: 7 },
      optipng: { optimizationLevel: 7 },
      mozjpeg: { quality: 80 },
      pngquant: { quality: [0.8, 0.9] },
      svgo: { plugins: [{ name: 'removeViewBox' }] }
    })
  ]
}
```

## Rollback Procedures

### Backend Rollback

#### Serverless Framework

```bash
# List deployments
serverless deploy list --stage production

# Rollback to previous version
serverless rollback --timestamp <timestamp> --stage production
```

#### AWS Lambda

```bash
# List versions
aws lambda list-versions-by-function \
  --function-name qfrag-backend-production-api

# Update alias to previous version
aws lambda update-alias \
  --function-name qfrag-backend-production-api \
  --name production \
  --function-version <previous-version>
```

### Frontend Rollback

#### Vercel

```bash
# List deployments
vercel ls

# Promote previous deployment
vercel promote <deployment-url> --scope=<team-name>
```

#### S3 + CloudFront

```bash
# Restore from backup
aws s3 sync s3://qfrag-frontend-backup/ s3://qfrag-frontend/ --delete

# Invalidate CloudFront cache
aws cloudfront create-invalidation \
  --distribution-id <distribution-id> \
  --paths "/*"
```

## Troubleshooting

### Common Issues

#### Backend Not Responding

1. Check CloudWatch logs
2. Verify environment variables
3. Check IAM permissions
4. Verify API Gateway configuration

#### Frontend Can't Connect to Backend

1. Check CORS configuration
2. Verify API endpoint URL
3. Check network tab in browser DevTools
4. Verify SSL certificates

#### High Latency

1. Check Lambda cold starts
2. Optimize bundle size
3. Enable CDN caching
4. Use connection pooling

### Debug Mode

Enable debug logging:

```bash
# Backend
export FLASK_DEBUG=True
export LOG_LEVEL=DEBUG

# Frontend
export VITE_DEBUG=true
```

## Security Checklist

- [ ] HTTPS enabled for all endpoints
- [ ] CORS properly configured
- [ ] Rate limiting enabled
- [ ] Input validation on all endpoints
- [ ] Dependencies updated and scanned
- [ ] Secrets stored securely (not in code)
- [ ] API keys rotated regularly
- [ ] Monitoring and alerting configured
- [ ] Backup and disaster recovery plan
- [ ] Security headers configured

## Cost Optimization

### AWS Lambda

- Use appropriate memory allocation
- Set reasonable timeout values
- Enable provisioned concurrency only if needed
- Monitor and optimize cold starts

### Vercel/Netlify

- Free tier sufficient for most use cases
- Monitor bandwidth usage
- Optimize asset sizes
- Enable caching

### Estimated Monthly Costs

**Small Scale (< 10,000 requests/month)**
- AWS Lambda: $0-5
- Vercel: $0 (free tier)
- Total: ~$5/month

**Medium Scale (< 100,000 requests/month)**
- AWS Lambda: $10-20
- Vercel: $0-20
- Total: ~$30/month

**Large Scale (< 1,000,000 requests/month)**
- AWS Lambda: $50-100
- Vercel Pro: $20
- CloudFlare: $20
- Total: ~$140/month

## Support

For deployment issues:
- Check documentation
- Review CloudWatch/Vercel logs
- Contact development team
- Open GitHub issue

---

**Last Updated**: 2026  
**Version**: 1.0  
**Maintainers**: Q-FRAG Development Team
