# MailFlowMonitor Helm Chart

A Kubernetes Helm chart for deploying MailFlowMonitor email monitoring application.

## Prerequisites

- Kubernetes 1.19+
- Helm 3.0+
- Docker image: `janben/mailflowmonitor`

## Quick Start

```bash
# Add the repository (if published)
helm repo add mailflowmonitor https://charts.example.com
helm repo update

# Install with default values
helm install mailflowmonitor ./mailflowmonitor

# Install with custom credentials
helm install mailflowmonitor ./mailflowmonitor \
  --set smtp.server=smtp.company.com \
  --set smtp.username=monitor \
  --set secrets.smtpPassword=password \
  --set exchange.serverUrl=imap.company.com \
  --set exchange.username=monitor@company.com \
  --set secrets.exchangePassword=password \
  --set secrets.apiKey=your-secure-api-key
```

## Production Deployment

```bash
# Using production values
helm install mailflowmonitor ./mailflowmonitor \
  -f k8s/values-prod.yaml \
  --set secrets.smtpPassword=<password> \
  --set secrets.exchangePassword=<password> \
  --set secrets.apiKey=<api-key>
```

## Configuration

Key configuration options in `values.yaml`:

### SMTP Configuration
- `smtp.server` - SMTP server address
- `smtp.port` - SMTP port (default: 587)
- `smtp.enableTls` - Enable TLS (default: true)
- `secrets.smtpPassword` - SMTP password

### Exchange Configuration
- `exchange.serverUrl` - IMAP/Exchange server address
- `exchange.username` - Exchange username
- `exchange.mailboxEmail` - Target mailbox email
- `secrets.exchangePassword` - Exchange password

### Monitoring Configuration
- `monitoring.intervalSeconds` - Check interval (default: 300)
- `monitoring.autoStart` - Auto-start monitoring (default: true)
- `monitoring.checkReceiptDelayMs` - Delay before checking receipt (default: 2000)
- `monitoring.deleteEmailWhenFound` - Delete emails after receipt check (default: false)
- `monitoring.maxRetryAttempts` - Retry attempts if not found (default: 3)
- `monitoring.autoCleanupEnabled` - Enable automatic cleanup (default: false)
- `monitoring.cleanupIntervalHours` - Cleanup interval in hours (default: 24)

## Accessing the Application

### Via Port Forward
```bash
kubectl port-forward svc/mailflowmonitor 5000:80
curl http://localhost:5000/api/health
```

### Via Ingress (if enabled)
```bash
# Check ingress
kubectl get ingress

# Access at: https://mailflowmonitor.company.com/api/health
```

## API Endpoints

- `GET /api/health` - Health check (no authentication)
- `GET /api/status` - Full monitoring status (requires API key)
- `GET /api/monitor/last-cycle` - Last cycle status (no authentication)
- `POST /api/monitor/cleanup` - Trigger cleanup (requires API key)
- `POST /api/monitor/start` - Start monitoring (requires API key)
- `POST /api/monitor/stop` - Stop monitoring (requires API key)

Include API key in header: `X-API-Key: your-api-key`

## Monitoring and Logging

### View logs
```bash
kubectl logs -f deployment/mailflowmonitor
```

### Check pod status
```bash
kubectl get pods -l app.kubernetes.io/name=mailflowmonitor
kubectl describe pod <pod-name>
```

### Monitor resource usage
```bash
kubectl top pods -l app.kubernetes.io/name=mailflowmonitor
```

## Scaling

Enable autoscaling in values or via Helm values:
```bash
helm upgrade mailflowmonitor ./mailflowmonitor \
  --set autoscaling.enabled=true \
  --set autoscaling.minReplicas=3 \
  --set autoscaling.maxReplicas=10
```

## Troubleshooting

### Pod won't start
```bash
kubectl logs <pod-name>
kubectl describe pod <pod-name>
kubectl get events
```

### Health check failing
```bash
kubectl exec -it <pod-name> -- curl http://localhost:5000/api/health
```

### Configuration issues
```bash
kubectl get configmap <release-name>-config -o yaml
kubectl get secret <release-name> -o yaml
```

## Upgrading

```bash
# Update Helm chart values
helm upgrade mailflowmonitor ./mailflowmonitor -f values.yaml

# Rollback if needed
helm rollback mailflowmonitor
```

## Uninstall

```bash
helm uninstall mailflowmonitor
```

## Support

For issues or questions, refer to the main MailFlowMonitor documentation.
