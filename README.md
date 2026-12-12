# MailFlowMonitor

A containerized C# application designed to monitor email flow through an organization's infrastructure. It performs end-to-end email delivery validation by sending test emails via SMTP and verifying receipt through Exchange Server 2019 integration.

## Overview

MailFlowMonitor runs as a background service with a comprehensive REST API for status monitoring and control. It continuously validates SMTP/Exchange connectivity and measures email delivery latency.

**Key Features:**
- Continuous SMTP/Exchange connectivity validation
- End-to-end email delivery pipeline health monitoring
- Automated alerting on delivery failures
- Configuration and monitoring via REST API
- Kubernetes-ready containerized deployment
- Comprehensive health checks and metrics

## Quick Start

### Prerequisites

- .NET 8 SDK
- Docker and Docker Compose (for containerized deployment)
- Exchange Server 2019 access (for production use)
- SMTP relay configuration

### Local Development

```bash
# Restore dependencies
dotnet restore

# Build solution
dotnet build

# Run tests
dotnet test

# Run API locally
cd src/MailFlowMonitor.Api
dotnet run

# API will be available at http://localhost:5000
```

### Docker Deployment

```bash
# Build and run with Docker Compose (development)
docker-compose -f docker-compose.dev.yml up

# Or production build
docker-compose up
```

## Architecture

### Project Structure

```
MailFlowMonitor/
├── src/
│   ├── MailFlowMonitor.Core/          # Models, interfaces, exceptions
│   ├── MailFlowMonitor.Services/      # Business logic and services
│   └── MailFlowMonitor.Api/           # REST API and hosting
├── tests/
│   └── MailFlowMonitor.Tests.Unit/    # Unit tests
├── docker/                             # Docker configuration
├── k8s/                               # Kubernetes manifests
└── global.json, Directory.Build.props # Build configuration
```

### Core Components

1. **EmailSenderService**: SMTP email sending with retry logic and connection pooling
2. **ExchangeMonitoringService**: EWS integration for Exchange Server 2019
3. **MonitoringBackgroundService**: Background hosted service for continuous monitoring
4. **StateManager**: Thread-safe in-memory state management
5. **REST API**: Comprehensive endpoints for status, control, and configuration

## API Endpoints

### Status Endpoints

- `GET /api/status` - Overall monitoring status and health
- `GET /api/health` - Simple health check (Kubernetes compatible)

### Email Information

- `GET /api/email/sent` - Last sent test email information
- `GET /api/email/received` - Last received test email in Exchange
- `GET /api/email/history` - Paginated email history

### Configuration

- `GET /api/config` - Current configuration (sensitive values redacted)

### Monitoring Control

- `POST /api/monitor/start` - Start monitoring service
- `POST /api/monitor/stop` - Stop monitoring service
- `POST /api/monitor/pause` - Pause monitoring temporarily
- `POST /api/monitor/resume` - Resume paused monitoring
- `GET /api/monitor/status` - Detailed monitoring status

### Testing

- `POST /api/test` - Trigger immediate test email send

## Configuration

### Environment Variables

```bash
# SMTP Configuration
SMTP_SERVER=smtp.company.com
SMTP_PORT=587
SMTP_USERNAME=monitor@company.com
SMTP_PASSWORD=<password>
SMTP_ENABLE_TLS=true
SMTP_TIMEOUT_SECONDS=30

# Email Configuration
EMAIL_SENDER=monitor@company.com
EMAIL_RECIPIENT=testbox@company.com
EMAIL_SUBJECT_PREFIX=MailFlowMonitor-Test
EMAIL_BODY=Test email from MailFlowMonitor - {timestamp}

# Exchange Configuration
EXCHANGE_SERVER_URL=https://exchange.company.com/EWS/Exchange.asmx
EXCHANGE_USERNAME=monitor@company.com
EXCHANGE_PASSWORD=<password>
EXCHANGE_MAILBOX_EMAIL=testbox@company.com
EXCHANGE_DOMAIN=company.com
EXCHANGE_TIMEOUT_SECONDS=30
EXCHANGE_USE_AUTODISCOVER=false
EXCHANGE_VERSION=Exchange2019
EXCHANGE_AUTH_METHOD=Basic
EXCHANGE_VERIFY_CERTIFICATE=true

# Monitoring Configuration
MONITORING_INTERVAL_SECONDS=300
MONITORING_AUTO_START=true
EMAIL_RETENTION_DAYS=7
ERROR_HISTORY_SIZE=50

# API Configuration
API_PORT=5000
API_TIMEOUT_SECONDS=30
LOGGING_LEVEL=Information

# Application Identification
APPLICATION_NAME=MailFlowMonitor
APPLICATION_VERSION=1.0.0
ENVIRONMENT=production
```

## Exchange Server 2019 Integration

MailFlowMonitor uses the **Microsoft.Exchange.WebServices** library (v2.2.x) for robust Exchange Server 2019 compatibility.

### Pre-Deployment Checklist

- Exchange Server 2019 is installed and functional
- EWS is enabled on the server (`Get-EWSVirtualDirectory`)
- Test mailbox exists with appropriate permissions
- Service account has permissions to test mailbox
- SMTP relay is configured and accessible
- TLS certificate is valid or self-signed certificate is accepted in development
- Network connectivity from container to Exchange server verified
- Autodiscover or explicit URL is resolvable from container
- Firewall allows HTTPS (443) and SMTP (587) traffic

### Authentication Methods

- **Basic Authentication** (recommended for containerized deployments)
- **NTLM** (Integrated Windows Authentication)
- **Kerberos** (for domain-joined applications)
- **Certificate-based** (optional for high-security environments)

## Deployment

### Docker

The application includes multi-stage Dockerfile for production build:

```bash
docker build -f docker/Dockerfile -t mailflowmonitor:latest .
docker run -p 5000:5000 -e SMTP_SERVER=smtp.company.com ... mailflowmonitor:latest
```

### Kubernetes

Deploy using provided manifests:

```bash
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/hpa.yaml
```

## Testing

### Unit Tests

```bash
dotnet test tests/MailFlowMonitor.Tests.Unit
```

### Integration Tests

Requires test Exchange mailbox and SMTP server:

```bash
dotnet test tests/MailFlowMonitor.Tests.Integration
```

## Logging

The application uses Serilog for structured logging. Log level can be configured via:

```json
{
  "Logging": {
    "LogLevel": {
      "Default": "Information",
      "Microsoft": "Warning",
      "System": "Warning"
    }
  }
}
```

## Health Checks

The application includes health checks for:

- **SMTP Connectivity** - Tests connection to configured SMTP server
- **Exchange Connectivity** - Tests connection to Exchange Server via EWS
- **Monitoring Service** - Checks if background monitoring is running

Health status is available at `GET /api/health`

## Performance Characteristics

- **API Response Time**: <500ms (target)
- **Email Send Latency**: <2 seconds
- **Exchange Check Latency**: <3 seconds
- **Memory Usage**: <256MB per container
- **CPU Usage**: <500m per container

## Error Handling & Retry Logic

### SMTP Retry Policy

- Immediate retry on first failure
- Exponential backoff: 2s, 5s, 10s, 30s
- Max retries: 4
- Circuit breaker after 3 consecutive failures (60s reset)

### Exchange Retry Policy

- Exponential backoff: 5s, 15s, 30s
- Max retries: 3
- Degraded state: Continue reporting last known results

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| 401 Unauthorized | Invalid credentials or auth method not configured | Verify username/password; ensure TLS is enabled; check NTLM/Basic auth config |
| 404 Not Found | Incorrect EWS endpoint URL | Verify URL format: `https://{server}/EWS/Exchange.asmx` |
| 429 Too Many Requests | Throttling policy exceeded | Implement exponential backoff; reduce polling frequency |
| SSL Certificate Error | Certificate validation failure | Verify certificate validity; disable verification in dev (not production) |
| Timeout | Slow network or overloaded server | Increase timeout; check server load; verify network connectivity |
| Mailbox Not Found | Incorrect mailbox email or no access permissions | Verify mailbox exists; check service account permissions |

## Development

### Building

```bash
dotnet build MailFlowMonitor.sln
```

### Running Tests

```bash
dotnet test
```

### Code Style

The project uses EditorConfig and enforces nullable reference types. Use latest C# language features.

## Security Considerations

- Never store credentials in source code
- Use environment variables or Key Vault in production
- Use certificate-based authentication where possible
- Rotate credentials regularly
- Audit access to credentials
- Always mask credentials in logs
- Use HTTPS for all Exchange connections
- Verify TLS certificates in production

## Monitoring & Metrics

The application exposes health checks and status information via:

- **Health Endpoint**: `GET /api/health`
- **Status Endpoint**: `GET /api/status` (includes metrics)
- **Kubernetes Probes**: Liveness and readiness checks configured

## License

Licensed under the proprietary MailFlowMonitor license.

## Support

For issues and questions, refer to the project documentation or contact the development team.

## References

- [ASP.NET Core Documentation](https://docs.microsoft.com/aspnet/core)
- [Exchange Web Services (EWS)](https://learn.microsoft.com/en-us/exchange/client-developer/exchange-web-services/)
- [Serilog Documentation](https://serilog.net)
- [Docker Documentation](https://docs.docker.com)
- [Project Plan](./project-plan.md)
