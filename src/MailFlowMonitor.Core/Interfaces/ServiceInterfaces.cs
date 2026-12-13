namespace MailFlowMonitor.Core.Interfaces;

using MailFlowMonitor.Core.Models;

public interface IEmailSenderService
{
    Task<EmailSendResult> SendTestEmailAsync(
        string? recipient = null,
        string? customSubject = null,
        CancellationToken cancellationToken = default);
}

public interface IExchangeMonitoringService
{
    Task<EmailReceiveResult> CheckForReceivedEmailAsync(
        string messageId,
        DateTime sentTime,
        CancellationToken cancellationToken = default);

    Task<IEnumerable<EmailItem>> GetRecentEmailsAsync(
        int hoursBack = 24,
        int maxResults = 100,
        CancellationToken cancellationToken = default);

    Task<bool> TestConnectivityAsync(CancellationToken cancellationToken = default);

    Task<bool> DeleteEmailAsync(string exchangeItemId, CancellationToken cancellationToken = default);

    Task<int> CleanupMonitoringEmailsAsync(CancellationToken cancellationToken = default);

    void ClearCache();
}

public interface IStateManager
{
    void Initialize();
    MonitoringState GetCurrentState();
    void SetStatus(MonitoringStatus status);
    void RecordSentEmail(EmailSendResult result);
    void RecordReceivedEmail(EmailReceiveResult result);
    void AddError(MonitoringError error);
    void ClearErrors();
    void RecordCycleCompletion(bool successful);
}

public interface IMonitoringService
{
    bool IsRunning { get; }
    bool IsPaused { get; }
    Task StartAsync(CancellationToken cancellationToken = default);
    Task StopAsync(CancellationToken cancellationToken = default);
    Task PauseAsync(CancellationToken cancellationToken = default);
    Task ResumeAsync(CancellationToken cancellationToken = default);
}
