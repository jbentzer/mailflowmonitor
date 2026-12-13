namespace MailFlowMonitor.Core.Models;

public class ApplicationSettings
{
    public SmtpSettings Smtp { get; set; } = new();
    public EmailSettings Email { get; set; } = new();
    public ExchangeSettings Exchange { get; set; } = new();
    public MonitoringSettings Monitoring { get; set; } = new();
    public string ApplicationName { get; set; } = "MailFlowMonitor";
    public string ApplicationVersion { get; set; } = "1.0.0";
}

public class SmtpSettings
{
    public string Server { get; set; } = string.Empty;
    public int Port { get; set; } = 587;
    public string Username { get; set; } = string.Empty;
    public string Password { get; set; } = string.Empty;
    public bool EnableTls { get; set; } = true;
    public int TimeoutSeconds { get; set; } = 30;
}

public class EmailSettings
{
    public string Sender { get; set; } = string.Empty;
    public string Recipient { get; set; } = string.Empty;
    public string SubjectPrefix { get; set; } = "MailFlowMonitor-Test";
    public string BodyTemplate { get; set; } = "Test email from MailFlowMonitor - {timestamp}";
}

public class ExchangeSettings
{
    public string ServerUrl { get; set; } = string.Empty;
    public string Username { get; set; } = string.Empty;
    public string Password { get; set; } = string.Empty;
    public string MailboxEmail { get; set; } = string.Empty;
    public string Domain { get; set; } = string.Empty;
    public int TimeoutSeconds { get; set; } = 30;
    public bool UseAutodiscover { get; set; } = false;
    public string ExchangeVersion { get; set; } = "Exchange2019";
    public string AuthenticationMethod { get; set; } = "Basic";
    public bool VerifyCertificate { get; set; } = true;
    public string? CertificatePath { get; set; }
}

public class MonitoringSettings
{
    public int IntervalSeconds { get; set; } = 300;
    public bool AutoStart { get; set; } = true;
    public int EmailRetentionDays { get; set; } = 7;
    public int ErrorHistorySize { get; set; } = 50;
    public int CheckReceiptDelayMs { get; set; } = 2000;
    public bool DeleteEmailWhenFound { get; set; } = false;
    public int MaxRetryAttempts { get; set; } = 3;
    public int RetryDelayMs { get; set; } = 1000;
    public bool AutoCleanupEnabled { get; set; } = false;
    public int CleanupIntervalHours { get; set; } = 24;
    public int MaxEmailsPerCleanup { get; set; } = 100;

    /// <summary>
    /// When the IMAP server lacks UIDPLUS, deleting a single email can only be completed by
    /// expunging every message flagged \Deleted in the inbox. If false (default), the email
    /// is left flagged but not expunged.
    /// </summary>
    public bool AllowFullExpungeFallback { get; set; } = false;
}
