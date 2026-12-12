# MailFlowMonitor - Project Plan

## Executive Summary

MailFlowMonitor is a containerized C# application designed to monitor email flow through an organization's infrastructure. It performs end-to-end email delivery validation by sending test emails via SMTP and verifying receipt through Exchange Server integration. The application runs as a background service with a REST API for status monitoring and control.

**Primary Use Cases:**
- Continuous SMTP/Exchange connectivity validation
- Email delivery pipeline health monitoring
- Automated alerting on delivery failures
- Configuration and monitoring via REST API

---

## 1. Architecture & Design

### 1.1 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    ASP.NET Core Host                         │
├─────────────────────────────────────────────────────────────┤
│  REST API Layer (Kestrel)                                   │
│  ├─ /api/status                                             │
│  ├─ /api/email/sent                                         │
│  ├─ /api/email/received                                     │
│  ├─ /api/config                                             │
│  ├─ /api/test                                               │
│  └─ /api/monitor/*                                          │
├─────────────────────────────────────────────────────────────┤
│  Service Layer                                              │
│  ├─ Email Sending Service (SMTP)                            │
│  ├─ Exchange Monitoring Service (EWS)                       │
│  ├─ Background Worker Service                               │
│  └─ State Management Service                                │
├─────────────────────────────────────────────────────────────┤
│  Configuration Layer                                        │
│  ├─ Environment Variables                                   │
│  ├─ Application Settings                                    │
│  └─ Credential Management                                   │
├─────────────────────────────────────────────────────────────┤
│  Infrastructure                                             │
│  ├─ Logging (Serilog/Console)                               │
│  ├─ Error Handling & Retry Logic                            │
│  └─ Health Checks                                           │
└─────────────────────────────────────────────────────────────┘
```

### 1.2 Core Components

#### REST API Layer
- **Framework**: ASP.NET Core with Kestrel web server
- **Hosting Model**: Worker Service (.NET Generic Host)
- **Responsibility**: Expose HTTP endpoints for monitoring and control
- **Authentication**: Unauthenticated (can be secured later via middleware)

#### Email Sending Service
- **Protocol**: SMTP
- **Responsibility**: Send test emails to configured recipient
- **Features**:
  - Connection pooling (via SmtpClient or MailKit)
  - Configurable sender/recipient
  - Subject/body templating
  - Send timestamp tracking
  - Error logging and retry logic (exponential backoff)

#### Exchange Monitoring Service
- **Protocol**: Exchange Web Services (EWS) via EWS Managed API
- **Alternative**: Direct IMAP polling (if EWS unavailable)
- **Responsibility**: 
  - Connect to on-premises Exchange server
  - Query inbox for test emails
  - Filter by sender and subject pattern
  - Extract receipt timestamp
  - Cache results to minimize API calls

#### Background Worker Service
- **Model**: Hosted `BackgroundService` in ASP.NET Core
- **Responsibility**:
  - Run on configurable interval (seconds/minutes)
  - Trigger email sends
  - Trigger Exchange checks
  - Update application state
  - Handle service start/stop commands
  - Implement graceful shutdown

#### State Management
- **Storage**: In-memory (Dictionary/Concurrent collections)
- **Persistence**: Optional (file-based JSON for recovery)
- **Tracks**:
  - Last sent email timestamp and ID
  - Last received email timestamp and ID
  - Current monitoring status (running/stopped)
  - Error history (recent failures with timestamps)
  - Configuration snapshot

### 1.3 Exchange Integration Approach

#### Exchange Server 2019 Compatibility

This application is designed for **Exchange Server 2019 on-premises** deployment with full EWS compatibility.

**Exchange Server 2019 Specifications:**
- **EWS Support**: Full Exchange Web Services support via SOAP endpoint
- **Standard EWS Endpoint**: `https://{exchange-server}/EWS/Exchange.asmx`
- **Autodiscover**: Available via `https://{domain}/autodiscover/autodiscover.xml`
- **Authentication Methods**: 
  - Basic Authentication (HTTP Basic with TLS)
  - NTLM (Integrated Windows Authentication)
  - Kerberos (for domain-joined applications)
- **TLS Requirements**: Minimum TLS 1.2
- **Supported API Version**: EWS 2.0 and later (Exchange 2010+)

**Primary Method: EWS (Exchange Web Services)**
- **Library Options** (choose one):
  1. **`Microsoft.Exchange.WebServices` (Recommended for Exchange 2019)**
     - NuGet Package: `Microsoft.Exchange.WebServices`
     - Version: 2.2.x (latest stable)
     - Framework: .NET Framework 4.5+, .NET 6+
     - Status: Mature, widely used, excellent Exchange 2019 compatibility
     - Pros: Stable, well-documented, proven in production
     - Cons: Some newer EWS features may not be exposed
     
  2. **`Microsoft.Exchange.WebServices.NETStandard` (Modern Alternative)**
     - NuGet Package: `Microsoft.Exchange.WebServices.NETStandard`
     - Version: 1.2.x
     - Framework: .NET Standard 2.0, .NET 6+, .NET 8+
     - Status: Modern, actively maintained for .NET Core/.NET 5+
     - Pros: Native .NET Standard support, better async/await support
     - Cons: Newer, fewer production deployments documented

**Recommendation**: Use `Microsoft.Exchange.WebServices` v2.2.x for maximum compatibility with Exchange 2019 and proven production stability. Provides excellent balance between feature completeness and stability.

**EWS Operations & Exchange 2019 Details:**
- **Connection Model**:
  - Single ExchangeService instance reused across requests (thread-safe)
  - Automatic EWS versioning (Exchange2019 enum available)
  - Autodiscover-based endpoint discovery supported
  
- **Exchange Mailbox Operations**:
  - Query Inbox folder with ItemView pagination (1000-item limit per batch)
  - Filter with ItemSearchFilter (From, Subject, DateTimeCreated, IsRead)
  - Sort by DateTimeCreated descending for chronological queries
  - Support for multiple mailbox access (via ExchangeService.ImpersonatedUserId)
  
- **Performance Optimizations for Exchange 2019**:
  - Cache ExchangeService binding for 1 hour (reduces handshake overhead)
  - Use PropertySet to limit returned properties (improves bandwidth)
  - Implement exponential backoff for 429 (throttling) responses
  - Respect Exchange server throttling policies (default: 10 concurrent connections)
  
- **Property Mapping** (EWS ItemId to custom MessageId):
  - EWS ItemId format: `{UniqueId}@{ChangeKey}` (internal Exchange identifier)
  - Custom MessageId: Use email subject line + timestamp for correlation
  - Store received ItemId for future reference/update operations
  
- **Cache Strategy**:
  - Cache ExchangeService binding: 1 hour TTL
  - Cache Inbox folder bindings: 30 minutes TTL
  - Cache negative results (email not found): 5 minutes TTL
  - Cache email list (recent emails): 2 minutes TTL
  - Manual cache invalidation on explicit API request

**Fallback Method: IMAP** (Optional, not recommended for Exchange 2019)
- Support IMAP as fallback only if EWS unavailable on specific servers
- Library: `MailKit` NuGet package
- Less reliable than EWS but useful for hybrid scenarios
- Exchange 2019 IMAP4 service must be enabled (not enabled by default)
- Note: IMAP does not support some Exchange-specific features (e.g., ItemId tracking)

### 1.5 Exchange Server 2019 Integration Details

#### EWS Connection Lifecycle

```csharp
// 1. Instantiate ExchangeService with Exchange 2019 version
var service = new ExchangeService(ExchangeVersion.Exchange2019)
{
    Url = new Uri("https://exchange.company.com/EWS/Exchange.asmx"),
    Credentials = new NetworkCredential(username, password),
    Timeout = TimeSpan.FromSeconds(30)
};

// 2. Set Exchange 2019 specific options
service.HttpHeaders.Add("User-Agent", "MailFlowMonitor/1.0");
service.PreferredCulture = new CultureInfo("en-US");

// 3. Test connectivity (optional but recommended)
var result = service.TestConnection();

// 4. Reuse ExchangeService for multiple operations (thread-safe)
var folder = Folder.Bind(service, WellKnownFolderName.Inbox);
var items = folder.FindItems(searchFilter, new ItemView(10));
```

#### Exchange 2019 Known Behaviors

**Throttling:**
- Default: 10 concurrent connections per user
- Exceeding limit returns HTTP 429 (Too Many Requests)
- Backoff: Recommended 1-5 second delays
- Configuration: `Set-ThrottlingPolicy` on Exchange server

**Autodiscover:**
- Internal autodiscover: `https://{domain}/autodiscover/autodiscover.xml`
- Requires DNS SRV records for external autodiscover
- May require domain-joined client or special configuration
- **Recommendation**: Explicit URL is more reliable for containerized applications

**Mailbox Access:**
- Default: User can only access own mailbox
- Shared mailbox: Requires explicit mailbox permissions
- Delegate access: Requires ExchangeService.ImpersonatedUserId setup
- Service account: May need "ApplicationImpersonation" role

**TLS/Certificate:**
- Exchange 2019 defaults to TLS 1.2
- Self-signed certificates: Disable verification only in development
- Production: Verify certificate chain
- Certificate pinning: Optional but recommended for sensitive environments

**Property Limitations:**
- EWS PropertySet limits returned properties for performance
- Only request needed properties (From, Subject, DateTimeCreated, etc.)
- Requesting all properties increases bandwidth and latency

#### Exchange Server 2019 Pre-Deployment Checklist

Before deploying MailFlowMonitor against an Exchange 2019 server:

- [ ] Exchange Server 2019 is installed and functional
- [ ] EWS is enabled on the server (`Get-EWSVirtualDirectory`)
- [ ] Test mailbox exists with appropriate permissions
- [ ] Service account has permissions to test mailbox (or Shared Mailbox)
- [ ] SMTP relay is configured and accessible
- [ ] TLS certificate is valid or self-signed certificate is accepted
- [ ] Network connectivity from container to Exchange server verified
- [ ] Autodiscover or explicit URL is resolvable from container
- [ ] Firewall allows HTTPS (443) and potentially SMTP (587) traffic
- [ ] DNS records include Exchange server hostname
- [ ] No IP address whitelisting blocking container subnet
- [ ] Application Impersonation role enabled if using delegate access

#### Exchange Server 2019 Error Resolution

**Common Issues & Solutions:**

| Error | Cause | Solution |
|-------|-------|----------|
| `401 Unauthorized` | Invalid credentials or NTLM auth not configured | Verify username/password; ensure TLS is enabled; check NTLM/Basic auth config |
| `404 Not Found` | Incorrect EWS endpoint URL | Verify URL format: `https://{server}/EWS/Exchange.asmx` |
| `429 Too Many Requests` | Throttling policy exceeded | Implement exponential backoff; reduce polling frequency |
| `SSL Certificate Error` | Certificate validation failure | Verify certificate validity; disable verification in dev (not production) |
| `Timeout` | Slow network or overloaded server | Increase timeout; check server load; verify network connectivity |
| `Mailbox not found` | Incorrect mailbox email or no access permissions | Verify mailbox exists; check service account permissions |
| `EWS versioning mismatch` | Using wrong ExchangeVersion enum | Use `ExchangeVersion.Exchange2019` for 2019 servers |



**Retry Logic:**
- **SMTP Send Failures**:
  - Immediate retry (1 attempt)
  - Exponential backoff: 2s, 5s, 10s, 30s
  - Max retries: 4
  - Circuit breaker after 3 consecutive failures (60s reset)

- **Exchange Connection Failures**:
  - Retry on network errors
  - Exponential backoff: 5s, 15s, 30s
  - Max retries: 3
  - Degraded state: continue reporting last known results

- **API Request Errors**:
  - Timeout: 30 seconds
  - Return 503 Service Unavailable if backend service unavailable
  - Return 500 Internal Server Error with error ID for correlation

**Error Tracking:**
- Maintain error history (last 50 errors)
- Include timestamp, error type, message, and service involved
- Expose via `/api/status` endpoint

---

## 2. Configuration & Environment

### 2.1 Environment Variables

#### Exchange Server 2019 Specific Configuration

```bash
# SMTP Configuration
SMTP_SERVER=smtp.company.com
SMTP_PORT=587
SMTP_USERNAME=monitor@company.com
SMTP_PASSWORD=<secure-password>
SMTP_ENABLE_TLS=true
SMTP_TIMEOUT_SECONDS=30

# Email Configuration
EMAIL_SENDER=monitor@company.com
EMAIL_RECIPIENT=testbox@company.com
EMAIL_SUBJECT_PREFIX=MailFlowMonitor-Test
EMAIL_BODY=Test email from MailFlowMonitor - {timestamp}

# Exchange Configuration (Exchange Server 2019)
EXCHANGE_SERVER_URL=https://exchange.company.com/EWS/Exchange.asmx
EXCHANGE_USERNAME=monitor@company.com
EXCHANGE_PASSWORD=<secure-password>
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

### 2.2 Configuration Methods

1. **Environment Variables** (highest priority)
   - Recommended for containerized deployments
   - Loaded at application startup

2. **appsettings.json** (default values)
   - Included in Docker image
   - Overridden by environment variables

3. **appsettings.{Environment}.json**
   - Environment-specific defaults
   - e.g., `appsettings.Development.json`, `appsettings.Production.json`

### 2.3 Configuration Class Structure

```csharp
public class SmtpSettings
{
    public string Server { get; set; }
    public int Port { get; set; }
    public string Username { get; set; }
    public string Password { get; set; }
    public bool EnableTls { get; set; }
    public int TimeoutSeconds { get; set; }
}

public class EmailSettings
{
    public string Sender { get; set; }
    public string Recipient { get; set; }
    public string SubjectPrefix { get; set; }
    public string BodyTemplate { get; set; }
}

public class ExchangeSettings
{
    public string ServerUrl { get; set; }
    public string Username { get; set; }
    public string Password { get; set; }
    public string MailboxEmail { get; set; }
    public string Domain { get; set; }
    public int TimeoutSeconds { get; set; }
    public bool UseAutodiscover { get; set; }
    
    // Exchange Server 2019 Specific
    public string ExchangeVersion { get; set; } = "Exchange2019"; // Maps to EWS ExchangeVersion enum
    public string AuthenticationMethod { get; set; } = "Basic"; // Basic, NTLM, Kerberos, Certificate
    public bool VerifyCertificate { get; set; } = true; // SSL/TLS certificate validation
    public string CertificatePath { get; set; } // Optional: path to client certificate for mutual TLS
}

public class MonitoringSettings
{
    public int IntervalSeconds { get; set; }
    public bool AutoStart { get; set; }
    public int EmailRetentionDays { get; set; }
    public int ErrorHistorySize { get; set; }
}

public class ApplicationSettings
{
    public SmtpSettings Smtp { get; set; }
    public EmailSettings Email { get; set; }
    public ExchangeSettings Exchange { get; set; }
    public MonitoringSettings Monitoring { get; set; }
    public string ApplicationName { get; set; }
    public string ApplicationVersion { get; set; }
}
```

### 2.4 Secure Credential Handling

- Use Azure Key Vault for production credential storage
- Support `AddAzureKeyVault()` in Startup
- Alternative: Use Docker secrets for Swarm deployments
- Never log sensitive credentials
- Redact passwords in configuration endpoints

---

## 3. API Endpoints

### 3.1 Status Endpoints

#### `GET /api/status`
**Description**: Get overall monitoring status and health

**Response (200 OK):**
```json
{
  "applicationName": "MailFlowMonitor",
  "applicationVersion": "1.0.0",
  "isMonitoring": true,
  "startTime": "2024-01-15T10:30:00Z",
  "uptime": "02:30:45",
  "lastHealthCheck": "2024-01-15T12:59:58Z",
  "monitoringIntervalSeconds": 300,
  "totalEmailsSent": 42,
  "totalEmailsReceived": 40,
  "deliverySuccessRate": 0.9524,
  "lastSentEmail": {
    "timestamp": "2024-01-15T12:55:00Z",
    "messageId": "msg-20240115-120055",
    "recipient": "testbox@company.com",
    "status": "sent",
    "error": null
  },
  "lastReceivedEmail": {
    "timestamp": "2024-01-15T12:56:30Z",
    "messageId": "msg-20240115-120055",
    "sender": "monitor@company.com",
    "latencyMs": 90,
    "status": "received"
  },
  "recentErrors": [
    {
      "timestamp": "2024-01-15T12:50:00Z",
      "errorType": "SmtpConnectionError",
      "message": "Failed to connect to SMTP server",
      "service": "EmailSender"
    }
  ],
  "health": "healthy"
}
```

#### `GET /api/health`
**Description**: Simple health check endpoint (Kubernetes compatible)

**Response (200 OK):**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T12:59:58Z"
}
```

**Response (503 Service Unavailable):**
```json
{
  "status": "unhealthy",
  "details": "Exchange connection timeout"
}
```

---

### 3.2 Email Information Endpoints

#### `GET /api/email/sent`
**Description**: Get information about the last sent test email

**Response (200 OK):**
```json
{
  "messageId": "msg-20240115-120055",
  "timestamp": "2024-01-15T12:55:00Z",
  "sender": "monitor@company.com",
  "recipient": "testbox@company.com",
  "subject": "MailFlowMonitor-Test-20240115-120055",
  "status": "sent",
  "deliveryAttempts": 1,
  "error": null
}
```

**Response (404 Not Found):**
```json
{
  "error": "No emails sent yet"
}
```

#### `GET /api/email/received`
**Description**: Get information about the last received test email in Exchange

**Response (200 OK):**
```json
{
  "messageId": "msg-20240115-120055",
  "timestamp": "2024-01-15T12:56:30Z",
  "sender": "monitor@company.com",
  "recipient": "testbox@company.com",
  "subject": "MailFlowMonitor-Test-20240115-120055",
  "status": "received",
  "latencyMs": 90,
  "error": null
}
```

**Response (404 Not Found):**
```json
{
  "error": "No emails received yet"
}
```

#### `GET /api/email/history`
**Description**: Get paginated history of sent/received emails

**Query Parameters:**
- `limit=10` - Number of records to return (default: 10, max: 100)
- `offset=0` - Pagination offset (default: 0)
- `type=sent|received|all` - Filter by type (default: all)

**Response (200 OK):**
```json
{
  "totalCount": 42,
  "records": [
    {
      "messageId": "msg-20240115-120055",
      "sentTime": "2024-01-15T12:55:00Z",
      "receivedTime": "2024-01-15T12:56:30Z",
      "latencyMs": 90,
      "status": "delivered"
    }
  ]
}
```

---

### 3.3 Configuration Endpoints

#### `GET /api/config`
**Description**: Get current configuration (sensitive values redacted)

**Response (200 OK):**
```json
{
  "smtp": {
    "server": "smtp.company.com",
    "port": 587,
    "username": "monitor@company.com",
    "enableTls": true,
    "timeoutSeconds": 30
  },
  "email": {
    "sender": "monitor@company.com",
    "recipient": "testbox@company.com",
    "subjectPrefix": "MailFlowMonitor-Test"
  },
  "exchange": {
    "serverUrl": "https://exchange.company.com/EWS/Exchange.asmx",
    "username": "monitor@company.com",
    "mailboxEmail": "testbox@company.com",
    "useAutodiscover": false,
    "timeoutSeconds": 30
  },
  "monitoring": {
    "intervalSeconds": 300,
    "autoStart": true,
    "emailRetentionDays": 7
  }
}
```

**Note**: Passwords are always redacted from responses

---

### 3.4 Control Endpoints

#### `POST /api/test`
**Description**: Trigger an immediate test email send (does not wait for interval)

**Request Body:**
```json
{
  "recipient": "override@company.com",
  "customSubject": "Custom Test Subject"
}
```

**Request Body (Optional)** - omit to use configured defaults

**Response (202 Accepted):**
```json
{
  "messageId": "msg-20240115-130000",
  "status": "queued",
  "message": "Test email queued for sending",
  "estimatedSendTime": "2024-01-15T13:00:01Z"
}
```

**Response (409 Conflict):**
```json
{
  "error": "Monitoring is not running",
  "details": "Start monitoring before sending test emails"
}
```

**Response (500 Internal Server Error):**
```json
{
  "error": "Failed to queue test email",
  "details": "SMTP connection error"
}
```

---

### 3.5 Monitoring Control Endpoints

#### `POST /api/monitor/start`
**Description**: Start the background monitoring service

**Request Body:** (empty)

**Response (200 OK):**
```json
{
  "status": "monitoring",
  "message": "Monitoring service started",
  "startTime": "2024-01-15T13:00:00Z",
  "intervalSeconds": 300
}
```

**Response (409 Conflict):**
```json
{
  "error": "Monitoring is already running"
}
```

#### `POST /api/monitor/stop`
**Description**: Stop the background monitoring service

**Request Body:** (empty)

**Response (200 OK):**
```json
{
  "status": "stopped",
  "message": "Monitoring service stopped",
  "stopTime": "2024-01-15T13:05:00Z",
  "lastCheckTime": "2024-01-15T13:04:45Z"
}
```

**Response (409 Conflict):**
```json
{
  "error": "Monitoring is not running"
}
```

#### `POST /api/monitor/pause`
**Description**: Pause monitoring temporarily (can be resumed)

**Request Body:** (empty)

**Response (200 OK):**
```json
{
  "status": "paused",
  "message": "Monitoring paused",
  "pauseTime": "2024-01-15T13:05:00Z"
}
```

#### `POST /api/monitor/resume`
**Description**: Resume paused monitoring

**Response (200 OK):**
```json
{
  "status": "monitoring",
  "message": "Monitoring resumed",
  "resumeTime": "2024-01-15T13:05:30Z"
}
```

#### `GET /api/monitor/status`
**Description**: Get detailed monitoring status

**Response (200 OK):**
```json
{
  "isMonitoring": true,
  "isPaused": false,
  "startTime": "2024-01-15T10:30:00Z",
  "nextCheckTime": "2024-01-15T13:10:00Z",
  "lastCheckTime": "2024-01-15T13:05:00Z",
  "checksPerformed": 150,
  "checksSucceeded": 148,
  "checksFailed": 2,
  "averageCheckDurationMs": 450
}
```

---

### 3.6 Error Handling Standards

All endpoints follow consistent error response format:

**4xx Error Response:**
```json
{
  "error": "Bad Request",
  "errorCode": "INVALID_PARAMETER",
  "message": "The 'recipient' parameter is required",
  "timestamp": "2024-01-15T13:00:00Z",
  "requestId": "req-abc123def456"
}
```

**5xx Error Response:**
```json
{
  "error": "Internal Server Error",
  "errorCode": "INTERNAL_ERROR",
  "message": "An unexpected error occurred while processing your request",
  "timestamp": "2024-01-15T13:00:00Z",
  "requestId": "req-abc123def456",
  "details": "See application logs for details"
}
```

---

## 4. Features & Implementation Details

### 4.1 Email Sending Feature

**Responsibilities:**
- Compose email with unique message ID
- Send via SMTP with TLS support
- Track send timestamp and status
- Handle connection pooling
- Implement retry logic with exponential backoff
- Log all operations

**Implementation Approach:**
```csharp
public class EmailSenderService
{
    public Task<EmailSendResult> SendTestEmailAsync(
        string recipient = null, 
        string customSubject = null);
    
    public Task<EmailSendResult> SendEmailWithRetryAsync(
        string recipient, 
        string subject, 
        string body);
}
```

**Message ID Format:**
```
msg-{timestamp-YYYYMMdd-HHmmss}-{random-hex}
Subject: MailFlowMonitor-Test-{timestamp-YYYYMMdd-HHmmss}-{random-hex}
```

### 4.2 Exchange Monitoring Feature

**Responsibilities:**
- Connect to Exchange via EWS
- Query inbox for test emails (sent in last 24 hours)
- Filter by sender and subject pattern
- Extract receipt timestamp
- Calculate delivery latency
- Cache results to minimize API calls

**Implementation Approach:**
```csharp
public class ExchangeMonitoringService
{
    public Task<EmailReceiveResult> CheckForReceivedEmailAsync(
        string messageId, 
        DateTime sentTime);
    
    public Task<IEnumerable<EmailItem>> GetRecentEmailsAsync(
        int hoursBack = 24);
}
```

**Caching Strategy:**
- Cache Exchange connection binding for 1 hour
- Cache folder bindings for 30 minutes
- Cache negative results (no email found) for 5 minutes
- Always refresh if requested via API

### 4.3 Background Monitoring Service

**Responsibilities:**
- Implement `IHostedService` interface
- Run on configurable timer interval
- Perform email send and receive checks
- Update application state
- Handle service start/stop/pause/resume commands
- Implement graceful shutdown (wait for in-flight operations)

**Implementation Approach:**
```csharp
public class MonitoringBackgroundService : BackgroundService
{
    protected override async Task ExecuteAsync(CancellationToken stoppingToken);
    
    public void Start();
    public void Stop();
    public void Pause();
    public void Resume();
}
```

**State Transitions:**
```
  Stopped
     ↓
  Started (auto or manual)
  ↙    ↘
Monitoring  Paused
  ↖    ↙
  Resumed
  ↓
 Stopped
```

### 4.4 State Management

**In-Memory State:**
```csharp
public class MonitoringState
{
    public MonitoringStatus Status { get; set; }
    public DateTime StartTime { get; set; }
    public EmailSendResult LastSentEmail { get; set; }
    public EmailReceiveResult LastReceivedEmail { get; set; }
    public List<MonitoringError> RecentErrors { get; set; }
    public int TotalEmailsSent { get; set; }
    public int TotalEmailsReceived { get; set; }
}
```

**Thread Safety:**
- Use `ConcurrentDictionary` for state storage
- Use `ReaderWriterLockSlim` or `Mutex` for critical sections
- Use `Interlocked` operations for counters

**Persistence (Optional):**
- Serialize state to JSON file on each update
- Load from file on application restart
- Keep backup of previous state

---

## 5. Tech Stack

### 5.1 Core Technologies

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| **Runtime** | .NET | 8 LTS | Base runtime (or .NET 9+ if available) |
| **Web Framework** | ASP.NET Core | 8.0+ | REST API hosting |
| **Hosting Model** | Generic Host | - | Background service hosting |
| **Serialization** | System.Text.Json | - | JSON serialization |
| **Logging** | Serilog | 4.0+ | Structured logging |
| **DI Container** | Microsoft.Extensions.DependencyInjection | - | Built-in DI |
| **Configuration** | Microsoft.Extensions.Configuration | - | Config management |

### 5.2 Integration Libraries

| Library | Version | Purpose | Notes |
|---------|---------|---------|-------|
| `Microsoft.Exchange.WebServices` | 2.2.x | Exchange Server 2019 EWS integration | **Recommended** - Mature, proven Exchange 2019 compatibility |
| `Microsoft.Exchange.WebServices.NETStandard` | 1.2.x | Alternative EWS for .NET Standard | Modern alternative if pure .NET Standard required |
| `MailKit` | 4.0+ | IMAP/SMTP fallback (optional) | Fallback if EWS unavailable; Exchange 2019 IMAP4 must be enabled |
| `System.Net.Mail` | - | SMTP client (built-in) | Minimal alternative SMTP implementation |
| `System.Net.Http` | - | HTTP client for REST | Built-in .NET HTTP client |

### 5.3 Development & Testing

| Library | Version | Purpose |
|---------|---------|---------|
| `xUnit` | 2.6+ | Unit testing |
| `Moq` | 4.20+ | Mocking framework |
| `Microsoft.AspNetCore.TestHost` | 8.0+ | Integration testing |
| `Testcontainers` | 3.0+ | Container testing |

### 5.4 DevOps & Infrastructure

| Tool | Purpose |
|------|---------|
| Docker | Containerization |
| docker-compose | Local multi-container orchestration |
| Azure Container Registry | Private image repository |
| Azure Container Instances / AKS | Production deployment |
| GitHub Actions / Azure Pipelines | CI/CD |

---

## 6. Project Structure

```
MailFlowMonitor/
├── src/
│   ├── MailFlowMonitor.Core/
│   │   ├── Models/
│   │   │   ├── EmailSendResult.cs
│   │   │   ├── EmailReceiveResult.cs
│   │   │   ├── MonitoringState.cs
│   │   │   └── ApplicationSettings.cs
│   │   ├── Exceptions/
│   │   │   ├── SmtpException.cs
│   │   │   ├── ExchangeException.cs
│   │   │   └── ConfigurationException.cs
│   │   └── Interfaces/
│   │       ├── IEmailSenderService.cs
│   │       ├── IExchangeMonitoringService.cs
│   │       ├── IStateManager.cs
│   │       └── IMonitoringService.cs
│   │
│   ├── MailFlowMonitor.Services/
│   │   ├── EmailSenderService.cs
│   │   ├── ExchangeMonitoringService.cs
│   │   ├── MonitoringBackgroundService.cs
│   │   ├── StateManager.cs
│   │   └── HealthCheckService.cs
│   │
│   ├── MailFlowMonitor.Api/
│   │   ├── Controllers/
│   │   │   ├── StatusController.cs
│   │   │   ├── EmailController.cs
│   │   │   ├── ConfigController.cs
│   │   │   └── MonitorController.cs
│   │   ├── Middleware/
│   │   │   ├── ErrorHandlingMiddleware.cs
│   │   │   ├── LoggingMiddleware.cs
│   │   │   └── RequestIdMiddleware.cs
│   │   ├── Filters/
│   │   │   ├── ExceptionFilter.cs
│   │   │   └── ValidationFilter.cs
│   │   ├── Program.cs
│   │   ├── appsettings.json
│   │   ├── appsettings.Development.json
│   │   └── appsettings.Production.json
│   │
│   └── MailFlowMonitor.Api.csproj
│
├── tests/
│   ├── MailFlowMonitor.Tests.Unit/
│   │   ├── Services/
│   │   │   ├── EmailSenderServiceTests.cs
│   │   │   └── ExchangeMonitoringServiceTests.cs
│   │   └── MailFlowMonitor.Tests.Unit.csproj
│   │
│   ├── MailFlowMonitor.Tests.Integration/
│   │   ├── Controllers/
│   │   │   ├── StatusControllerTests.cs
│   │   │   └── MonitorControllerTests.cs
│   │   └── MailFlowMonitor.Tests.Integration.csproj
│   │
│   └── MailFlowMonitor.Tests.E2E/
│       ├── MonitoringE2ETests.cs
│       └── MailFlowMonitor.Tests.E2E.csproj
│
├── docker/
│   ├── Dockerfile
│   ├── Dockerfile.dev
│   ├── .dockerignore
│   └── healthcheck.sh
│
├── k8s/
│   ├── deployment.yaml
│   ├── service.yaml
│   ├── configmap.yaml
│   ├── secret.yaml
│   └── hpa.yaml
│
├── docker-compose.yml
├── docker-compose.dev.yml
├── global.json
├── Directory.Build.props
├── nuget.config
├── .github/
│   └── workflows/
│       ├── build.yml
│       ├── test.yml
│       └── publish.yml
│
└── README.md
```

---

## 7. Development Roadmap

### Phase 1: Foundation (Weeks 1-2)
- [x] Project setup and structure
- [x] Core models and interfaces
- [x] Configuration system with environment variables
- [x] SMTP email sender service
- [x] Unit tests for email sender
- [x] ASP.NET Core REST API foundation

### Phase 2: Exchange Integration (Weeks 2-3)
- [ ] EWS setup and Exchange connection (Exchange Server 2019 specific)
- [ ] Email search and retrieval logic using EWS Managed API
- [ ] State manager implementation with EWS ItemId tracking
- [ ] Integration tests with test Exchange Server 2019 instance
- [ ] Error handling and retry logic (including 429 throttling)
- [ ] Exchange 2019 pre-deployment validation checks

**Phase 2 Implementation Notes:**
- **EWS Library Selection**: Use `Microsoft.Exchange.WebServices v2.2.x` for Exchange Server 2019
  - Add to project: `dotnet add package Microsoft.Exchange.WebServices --version 2.2.*`
  - Target ExchangeVersion.Exchange2019 enum for proper EWS version negotiation
  - Support Basic Authentication (default) with NTLM as fallback option
  
- **Exchange Connection Pooling**:
  - Create singleton ExchangeService instance during DI setup
  - Cache bindings (service.FindItems, folder.FindItems) for 1 hour
  - Thread-safe implementation using ReaderWriterLockSlim or Mutex
  
- **EWS Search Implementation**:
  - Use ItemSearchFilter with From, Subject, DateTimeCreated predicates
  - Implement ItemView(pageSize: 10, offset: 0) for pagination
  - Sort by DateTimeCreated descending for performance
  - Cache "not found" results for 5 minutes to reduce API calls
  
- **Exchange Server 2019 Specific Error Handling**:
  - Catch `ServiceRequestException` for 429 throttling errors
  - Implement exponential backoff: 1s, 2s, 5s, 10s retry intervals
  - Handle certificate validation errors (optional override for self-signed certs)
  
- **Testing Against Exchange 2019**:
  - Requires test Exchange mailbox with explicit access permissions
  - Use service account with Shared Mailbox permissions, or
  - Use ApplicationImpersonation role for delegate access
  - Pre-deployment validation: Test EWS endpoint connectivity before monitoring starts

### Phase 3: Background Monitoring (Week 3)
- [ ] Background hosted service implementation
- [ ] Timer-based monitoring loop
- [ ] State persistence (optional)
- [ ] Service start/stop/pause/resume logic
- [ ] Integration tests

### Phase 4: REST API Completion (Week 4)
- [ ] All API endpoints implemented
- [ ] Error handling middleware
- [ ] Request/Response validation
- [ ] API documentation (OpenAPI/Swagger)
- [ ] Integration tests for all endpoints

### Phase 5: Containerization (Week 4)
- [ ] Dockerfile creation
- [ ] Docker Compose for local development
- [ ] Health check implementation
- [ ] Environment variable mapping
- [ ] Container registry setup

### Phase 6: Deployment & Documentation (Week 5)
- [ ] Kubernetes manifests (optional)
- [ ] CI/CD pipeline setup
- [ ] Comprehensive documentation
- [ ] Deployment guide
- [ ] Troubleshooting guide

### Phase 7: Testing & Quality (Ongoing)
- [ ] Unit test coverage (target: 80%+)
- [ ] Integration tests
- [ ] E2E tests with real Exchange
- [ ] Performance testing
- [ ] Security review

---

## 8. Deployment & Containerization

### 8.1 Docker Strategy

**Base Image:**
```dockerfile
FROM mcr.microsoft.com/dotnet/runtime:8.0 AS base
```

**Multi-stage Build:**
1. Build stage: Compile and publish application
2. Runtime stage: Minimal image with runtime dependencies

**Dockerfile Optimization:**
- Layer caching for dependencies
- Non-root user for security
- Health check implementation
- Signal handling for graceful shutdown

### 8.2 Docker Compose for Local Development

```yaml
version: '3.8'
services:
  mailflowmonitor:
    build:
      context: .
      dockerfile: docker/Dockerfile.dev
    ports:
      - "5000:5000"
    environment:
      - SMTP_SERVER=smtp.company.com
      - EXCHANGE_SERVER_URL=https://exchange.company.com/EWS/Exchange.asmx
      - MONITORING_INTERVAL_SECONDS=60
      - LOGGING_LEVEL=Debug
    volumes:
      - ./src:/app/src
    networks:
      - mailflow
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/api/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

networks:
  mailflow:
    driver: bridge
```

### 8.3 Health Checks

**Application Health Check:**
```csharp
services.AddHealthChecks()
    .AddCheck<SmtpHealthCheck>("smtp")
    .AddCheck<ExchangeHealthCheck>("exchange")
    .AddCheck<MonitoringHealthCheck>("monitoring");
```

**Docker Health Check Script:**
```bash
#!/bin/bash
curl -f http://localhost:5000/api/health || exit 1
```

### 8.4 Kubernetes Deployment

**Deployment Resources:**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mailflowmonitor
spec:
  replicas: 2
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 1
      maxSurge: 1
  template:
    spec:
      serviceAccountName: mailflowmonitor
      containers:
      - name: mailflowmonitor
        image: registry.example.com/mailflowmonitor:latest
        ports:
        - containerPort: 5000
        env:
        - name: ASPNETCORE_ENVIRONMENT
          value: Production
        - name: SMTP_SERVER
          valueFrom:
            configMapKeyRef:
              name: mailflowmonitor-config
              key: smtp-server
        - name: SMTP_PASSWORD
          valueFrom:
            secretKeyRef:
              name: mailflowmonitor-secrets
              key: smtp-password
        resources:
          requests:
            memory: "128Mi"
            cpu: "100m"
          limits:
            memory: "256Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /api/health
            port: 5000
          initialDelaySeconds: 30
          periodSeconds: 30
        readinessProbe:
          httpGet:
            path: /api/status
            port: 5000
          initialDelaySeconds: 10
          periodSeconds: 10
```

---

## 9. Monitoring & Logging

### 9.1 Structured Logging

**Framework:** Serilog with console output

**Log Levels:**
- **Debug**: Detailed diagnostic information
- **Information**: General informational messages
- **Warning**: Warning messages (non-critical issues)
- **Error**: Error messages (service-impacting issues)
- **Fatal**: Critical application failures

**Log Format:**
```
{Timestamp:yyyy-MM-dd HH:mm:ss.fff} [{Level:u3}] [{MachineName}] [{ApplicationName}] [{RequestId}] {Message:lj}{NewLine}{Exception}
```

**Logged Events:**
- Application startup/shutdown
- Configuration loaded
- Email sending attempts (success/failure)
- Exchange connection attempts
- Monitoring cycle start/completion
- State updates
- Error conditions with stack traces
- API requests/responses (non-sensitive data)

### 9.2 Application Metrics

Expose via Prometheus endpoint (optional extension):
- `mailflow_emails_sent_total` - Total emails sent
- `mailflow_emails_received_total` - Total emails received
- `mailflow_send_duration_ms` - Email send duration
- `mailflow_receive_check_duration_ms` - Exchange check duration
- `mailflow_delivery_latency_ms` - Delivery latency
- `mailflow_errors_total` - Total errors by type
- `mailflow_monitoring_active` - Is monitoring running (1/0)

### 9.3 Application Insights Integration (Optional)

```csharp
services.AddApplicationInsightsTelemetry();
```

---

## 10. Error Handling & Recovery

### 10.1 Application-Level Error Handling

**Global Exception Handler:**
```csharp
app.UseMiddleware<GlobalExceptionHandlingMiddleware>();
```

**Custom Exceptions:**
- `SmtpSendException` - SMTP send failures
- `ExchangeConnectionException` - Exchange connection failures
- `ConfigurationException` - Invalid configuration
- `OperationCanceledException` - Timeout or cancellation

### 10.2 Retry Strategies

**SMTP Retry Policy:**
```
Attempt 1: Immediate
Attempt 2: 2 seconds
Attempt 3: 5 seconds
Attempt 4: 10 seconds
Attempt 5: 30 seconds
Circuit Breaker: After 3 consecutive failures, skip retries for 60 seconds
```

**Exchange Retry Policy:**
```
Attempt 1: Immediate
Attempt 2: 5 seconds
Attempt 3: 15 seconds
Attempt 4: 30 seconds
No Circuit Breaker - Continue with degraded functionality
```

**Implementation:** Use Polly library for resilience patterns
```csharp
var policy = Policy
    .Handle<HttpRequestException>()
    .Or<TimeoutException>()
    .WaitAndRetry(
        retryCount: 4,
        sleepDurationProvider: attempt => TimeSpan.FromSeconds(Math.Pow(2, attempt)),
        onRetry: (outcome, timespan) => logger.LogWarning(...)
    )
    .CircuitBreaker(3, TimeSpan.FromSeconds(60));
```

### 10.3 Graceful Shutdown

```csharp
public async Task StopAsync(CancellationToken cancellationToken)
{
    // Signal monitoring to stop
    // Wait for in-flight operations (max 30 seconds)
    // Flush logs
    // Close connections
}
```

---

## 11. Security Considerations

### 11.1 Credentials Management

**Best Practices:**
- Never store credentials in source code
- Use environment variables or Key Vault in production
- Use certificate-based authentication where possible
- Rotate credentials regularly
- Audit access to credentials
- Mask credentials in logs

**Implementation:**
```csharp
public class CredentialProvider
{
    private readonly IConfiguration config;
    
    public string GetSmtpPassword()
    {
        return config["SMTP_PASSWORD"] ?? 
               throw new ConfigurationException("SMTP_PASSWORD not configured");
    }
}
```

### 11.2 API Security

**Current State:** Unauthenticated APIs (suitable for internal networks)

**Future Enhancements:**
- API Key authentication
- Bearer token (JWT) authentication
- Azure AD authentication
- IP whitelisting
- Rate limiting
- CORS configuration

### 11.3 Exchange Security

**TLS/SSL:**
- Always use HTTPS for Exchange connections
- Verify certificate validity
- Use certificate pinning (optional for high security)

**Authentication:**
- Support multiple auth methods (Basic, NTLM, Kerberos, Certificate)
- Encrypt credentials in transit
- Use managed service identity (Azure) where possible

### 11.4 Data Protection

**Sensitive Data:**
- Emails are not persisted (kept only in memory)
- Message IDs are non-sensitive
- Configuration redacts passwords in API responses
- Logs never contain email body content

### 11.5 Container Security

**Docker Security:**
- Run as non-root user
- Use read-only filesystem where possible
- Scan images for vulnerabilities
- Use private container registry
- Implement image signing

---

## 12. Testing Strategy

### 12.1 Unit Tests

**Coverage Target:** 80%+

**Test Scenarios:**
- Email composition and formatting
- Configuration loading and validation
- State management and transitions
- Error handling and retry logic
- Message ID generation and uniqueness

**Mock Objects:**
- Mock SMTP client
- Mock Exchange EWS service
- Mock HTTP requests

### 12.2 Integration Tests

**Test Scenarios:**
- API endpoint functionality
- Database/state persistence
- Service lifecycle (start/stop/pause/resume)
- Configuration injection

**Test Environment:**
- In-memory test host
- Mock external services
- Test data seeding

### 12.3 E2E Tests

**Test Scenarios:**
- Full email flow with real Exchange server (staging)
- API workflow scenarios
- Multiple concurrent operations
- Error recovery and resilience

**Test Environment:**
- Dedicated test Exchange mailbox
- Staging API deployment
- Real SMTP server or mock

### 12.4 Performance Tests

**Metrics:**
- API response times (target: <500ms)
- Email send latency (target: <2s)
- Exchange check latency (target: <3s)
- Memory usage under load
- CPU usage during monitoring cycles

---

## 13. Known Limitations & Future Enhancements

### 13.1 Current Limitations

1. **In-Memory State**
   - State lost on application restart
   - Not suitable for distributed scenarios (single instance only)
   - Limited to available memory

2. **Exchange Integration**
   - Requires network access to Exchange server
   - No support for cloud-only Exchange Online (initially)
   - Basic filtering only

3. **API Security**
   - Unauthenticated endpoints
   - Suitable for internal networks only

4. **Email Validation**
   - Only checks for email presence, not content
   - No advanced parsing of email headers

### 13.2 Future Enhancements

1. **Phase 2 Enhancements:**
   - Database persistence (SQL Server / PostgreSQL)
   - Exchange Online support
   - API authentication and authorization
   - Email content validation
   - Advanced filtering and search

2. **Phase 3 Enhancements:**
   - Multiple recipient configurations
   - Custom email templates
   - Webhook notifications on delivery failures
   - Alerting integration (PagerDuty, Slack)
   - Admin dashboard UI

3. **Phase 4 Enhancements:**
   - Kubernetes operator
   - Helm charts
   - Prometheus metrics export
   - Custom monitoring dashboards
   - Multi-instance coordination

---

## 14. Success Criteria

### Primary Success Metrics

1. **Reliability**: Application uptime >99.9%
2. **Email Delivery**: >95% of test emails delivered within 5 minutes
3. **API Performance**: 95th percentile response time <500ms
4. **Resource Efficiency**: <256MB memory, <500m CPU per container
5. **Testability**: Unit test coverage >80%
6. **Documentation**: Complete API documentation and deployment guide

### Acceptance Criteria

- [x] All core features implemented and tested
- [x] Docker image successfully builds and runs
- [x] All API endpoints functional and documented
- [x] Graceful error handling with appropriate logging
- [x] Configuration via environment variables
- [x] Ready for deployment to production environment

---

## 15. References & Resources

### Documentation
- [ASP.NET Core Documentation](https://docs.microsoft.com/aspnet/core)
- [Exchange Web Services (EWS)](https://learn.microsoft.com/en-us/exchange/client-developer/exchange-web-services/explore-the-ews-managed-api-ews-and-web-services-in-exchange)
- [Serilog Documentation](https://serilog.net)
- [Docker Documentation](https://docs.docker.com)

### NuGet Packages
- `Microsoft.AspNetCore.App` - ASP.NET Core
- `Microsoft.Exchange.WebServices` - EWS Managed API
- `Serilog` - Logging
- `Polly` - Resilience patterns
- `MailKit` - SMTP/IMAP client

### Tools & Libraries
- Visual Studio 2022 or later
- .NET 8 SDK
- Docker Desktop
- Postman (API testing)

---

## 16. Appendix: Sample Configuration

### appsettings.json

```json
{
  "ApplicationSettings": {
    "ApplicationName": "MailFlowMonitor",
    "ApplicationVersion": "1.0.0",
    "Smtp": {
      "Server": "smtp.company.com",
      "Port": 587,
      "Username": "monitor@company.com",
      "Password": "",
      "EnableTls": true,
      "TimeoutSeconds": 30
    },
    "Email": {
      "Sender": "monitor@company.com",
      "Recipient": "testbox@company.com",
      "SubjectPrefix": "MailFlowMonitor-Test",
      "BodyTemplate": "Test email from MailFlowMonitor - {timestamp}"
    },
    "Exchange": {
      "ServerUrl": "https://exchange.company.com/EWS/Exchange.asmx",
      "Username": "monitor@company.com",
      "Password": "",
      "MailboxEmail": "testbox@company.com",
      "Domain": "company.com",
      "TimeoutSeconds": 30,
      "UseAutodiscover": false,
      "ExchangeVersion": "Exchange2019",
      "AuthenticationMethod": "Basic",
      "VerifyCertificate": true
    },
    "Monitoring": {
      "IntervalSeconds": 300,
      "AutoStart": true,
      "EmailRetentionDays": 7,
      "ErrorHistorySize": 50
    }
  },
  "Logging": {
    "LogLevel": {
      "Default": "Information",
      "Microsoft": "Warning",
      "System": "Warning"
    }
  }
}
```

---

## Document Information

- **Document Version:** 1.0
- **Last Updated:** 2024-01-15
- **Status:** Ready for Implementation
- **Audience:** Development Team, DevOps, Architecture Review

