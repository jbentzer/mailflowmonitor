namespace MailFlowMonitor.Core.Models;

public class EmailSendResult
{
    public string MessageId { get; set; } = string.Empty;
    public DateTime Timestamp { get; set; }
    public string Sender { get; set; } = string.Empty;
    public string Recipient { get; set; } = string.Empty;
    public string Subject { get; set; } = string.Empty;
    public string Status { get; set; } = "pending";
    public int DeliveryAttempts { get; set; } = 1;
    public string? Error { get; set; }
    public string? ExceptionDetails { get; set; }
}

public class EmailReceiveResult
{
    public string MessageId { get; set; } = string.Empty;
    public DateTime Timestamp { get; set; }
    public string Sender { get; set; } = string.Empty;
    public string Recipient { get; set; } = string.Empty;
    public string Subject { get; set; } = string.Empty;
    public string Status { get; set; } = "pending";
    public long LatencyMs { get; set; }
    public string? Error { get; set; }
    public string? ExceptionDetails { get; set; }
    public string? ExchangeItemId { get; set; }
}

public class EmailItem
{
    public string MessageId { get; set; } = string.Empty;
    public DateTime SentTime { get; set; }
    public DateTime ReceivedTime { get; set; }
    public long LatencyMs { get; set; }
    public string Status { get; set; } = string.Empty;
}

public class MonitoringState
{
    public MonitoringStatus Status { get; set; }
    public DateTime StartTime { get; set; }
    public EmailSendResult? LastSentEmail { get; set; }
    public EmailReceiveResult? LastReceivedEmail { get; set; }
    public List<MonitoringError> RecentErrors { get; set; } = new();
    public int TotalEmailsSent { get; set; }
    public int TotalEmailsReceived { get; set; }
    public DateTime LastCheckTime { get; set; }
    public bool LastCycleSuccessful { get; set; }
    public DateTime? LastCycleTime { get; set; }
}

public class MonitoringError
{
    public DateTime Timestamp { get; set; }
    public string ErrorType { get; set; } = string.Empty;
    public string Message { get; set; } = string.Empty;
    public string Service { get; set; } = string.Empty;
}

public enum MonitoringStatus
{
    Stopped,
    Monitoring,
    Paused,
    Error
}

public class HealthCheckResponse
{
    public string Status { get; set; } = "unknown";
    public DateTime Timestamp { get; set; } = DateTime.UtcNow;
    public string? Details { get; set; }
}
