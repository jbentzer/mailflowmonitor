namespace MailFlowMonitor.Services;

using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;
using Microsoft.Extensions.Hosting;
using Microsoft.Extensions.Logging;

public class MonitoringBackgroundService : BackgroundService, IMonitoringService
{
    private readonly ApplicationSettings _settings;
    private readonly IEmailSenderService _emailSender;
    private readonly IExchangeMonitoringService _exchangeMonitor;
    private readonly IStateManager _stateManager;
    private readonly ILogger<MonitoringBackgroundService> _logger;
    // Cancelled when the host shuts down; every monitoring loop is linked to it,
    // however it was started (AutoStart or the API).
    private readonly CancellationTokenSource _shutdownCts = new();
    private CancellationTokenSource? _monitoringCts;
    private Task? _monitoringTask;
    private bool _isRunning;
    private bool _isPaused;
    private DateTime _lastCleanupTime = DateTime.MinValue;

    public MonitoringBackgroundService(
        ApplicationSettings settings,
        IEmailSenderService emailSender,
        IExchangeMonitoringService exchangeMonitor,
        IStateManager stateManager,
        ILogger<MonitoringBackgroundService> logger)
    {
        _settings = settings ?? throw new ArgumentNullException(nameof(settings));
        _emailSender = emailSender ?? throw new ArgumentNullException(nameof(emailSender));
        _exchangeMonitor = exchangeMonitor ?? throw new ArgumentNullException(nameof(exchangeMonitor));
        _stateManager = stateManager ?? throw new ArgumentNullException(nameof(stateManager));
        _logger = logger ?? throw new ArgumentNullException(nameof(logger));
    }

    public bool IsRunning => _isRunning;
    public bool IsPaused => _isPaused;

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        if (_settings.Monitoring.AutoStart)
        {
            await StartMonitoringAsync();
        }

        while (!stoppingToken.IsCancellationRequested)
        {
            await Task.Delay(1000, stoppingToken);
        }
    }

    public override async Task StopAsync(CancellationToken cancellationToken)
    {
        // Host shutdown: stop the monitoring loop even if it was started via the API.
        _shutdownCts.Cancel();

        if (_monitoringTask is not null)
        {
            // Wait for the loop to finish, but no longer than the host allows.
            await Task.WhenAny(_monitoringTask, Task.Delay(Timeout.Infinite, cancellationToken));
        }

        _isRunning = false;
        _isPaused = false;
        _stateManager.SetStatus(MonitoringStatus.Stopped);

        await base.StopAsync(cancellationToken);
    }

    public override void Dispose()
    {
        _monitoringCts?.Dispose();
        _shutdownCts.Dispose();
        base.Dispose();
        GC.SuppressFinalize(this);
    }

    // Explicit implementations: BackgroundService already defines StartAsync/StopAsync
    // for the host lifecycle, so the monitoring start/stop must not hide them.
    Task IMonitoringService.StartAsync(CancellationToken cancellationToken) => StartMonitoringAsync();

    Task IMonitoringService.StopAsync(CancellationToken cancellationToken) => StopMonitoringAsync(cancellationToken);

    private async Task StartMonitoringAsync()
    {
        if (_isRunning)
        {
            _logger.LogWarning("Monitoring is already running");
            return;
        }

        _isRunning = true;
        _isPaused = false;
        // Link to the service's shutdown token, not the caller's: the caller's token may be
        // an HTTP request's, which must not bound the loop's lifetime.
        _monitoringCts?.Dispose();
        _monitoringCts = CancellationTokenSource.CreateLinkedTokenSource(_shutdownCts.Token);
        _stateManager.SetStatus(MonitoringStatus.Monitoring);

        _logger.LogInformation("Starting monitoring service");

        var token = _monitoringCts.Token;
        _monitoringTask = Task.Run(() => MonitoringLoop(token), token);
    }

    private async Task StopMonitoringAsync(CancellationToken cancellationToken)
    {
        if (!_isRunning)
        {
            _logger.LogWarning("Monitoring is not running");
            return;
        }

        _isRunning = false;
        _monitoringCts?.Cancel();
        _stateManager.SetStatus(MonitoringStatus.Stopped);

        _logger.LogInformation("Stopping monitoring service");
        await Task.Delay(500, cancellationToken);
    }

    public async Task PauseAsync(CancellationToken cancellationToken = default)
    {
        if (!_isRunning || _isPaused)
        {
            _logger.LogWarning("Cannot pause: monitoring not running or already paused");
            return;
        }

        _isPaused = true;
        _stateManager.SetStatus(MonitoringStatus.Paused);
        _logger.LogInformation("Paused monitoring service");
    }

    public async Task ResumeAsync(CancellationToken cancellationToken = default)
    {
        if (!_isRunning || !_isPaused)
        {
            _logger.LogWarning("Cannot resume: monitoring not paused");
            return;
        }

        _isPaused = false;
        _stateManager.SetStatus(MonitoringStatus.Monitoring);
        _logger.LogInformation("Resumed monitoring service");
    }

    private async Task MonitoringLoop(CancellationToken cancellationToken)
    {
        while (!cancellationToken.IsCancellationRequested)
        {
            try
            {
                var cycleStartTime = DateTime.UtcNow;
                bool cycleSuccessful = false;

                if (_isPaused)
                {
                    await Task.Delay(1000, cancellationToken);
                    continue;
                }

                // Send test email
                var sendResult = await _emailSender.SendTestEmailAsync(cancellationToken: cancellationToken);
                _stateManager.RecordSentEmail(sendResult);

                if (sendResult.Status == "sent")
                {
                    // Wait before checking for received email
                    await Task.Delay(_settings.Monitoring.CheckReceiptDelayMs, cancellationToken);

                    // Check for received email with retries
                    EmailReceiveResult receiveResult = new() { Status = "not_found" };
                    for (int attempt = 0; attempt < _settings.Monitoring.MaxRetryAttempts; attempt++)
                    {
                        receiveResult = await _exchangeMonitor.CheckForReceivedEmailAsync(
                            sendResult.MessageId,
                            sendResult.Timestamp,
                            cancellationToken);

                        if (receiveResult.Status == "received")
                        {
                            _logger.LogInformation($"Email found on attempt {attempt + 1}: {receiveResult.MessageId}");
                            break;
                        }

                        if (attempt < _settings.Monitoring.MaxRetryAttempts - 1)
                        {
                            _logger.LogDebug($"Email not found on attempt {attempt + 1}, retrying in {_settings.Monitoring.RetryDelayMs}ms");
                            await Task.Delay(_settings.Monitoring.RetryDelayMs, cancellationToken);
                        }
                    }

                    _stateManager.RecordReceivedEmail(receiveResult);
                    cycleSuccessful = receiveResult.Status == "received";

                    if (cycleSuccessful)
                    {
                        _logger.LogInformation($"Email received successfully: {receiveResult.MessageId}");

                        // Delete email if configured
                        if (_settings.Monitoring.DeleteEmailWhenFound && !string.IsNullOrEmpty(receiveResult.ExchangeItemId))
                        {
                            var deleteResult = await _exchangeMonitor.DeleteEmailAsync(receiveResult.ExchangeItemId, cancellationToken);
                            if (deleteResult)
                            {
                                _logger.LogInformation($"Email deleted: {receiveResult.MessageId}");
                            }
                            else
                            {
                                _logger.LogWarning($"Failed to delete email: {receiveResult.MessageId}");
                            }
                        }
                    }
                    else
                    {
                        _logger.LogWarning($"Email not received after {_settings.Monitoring.MaxRetryAttempts} attempts: {receiveResult.MessageId}");
                    }
                }

                _stateManager.RecordCycleCompletion(cycleSuccessful);

                // Check if cleanup is due
                if (_settings.Monitoring.AutoCleanupEnabled)
                {
                    var timeSinceLastCleanup = DateTime.UtcNow - _lastCleanupTime;
                    if (timeSinceLastCleanup.TotalHours >= _settings.Monitoring.CleanupIntervalHours)
                    {
                        try
                        {
                            _logger.LogInformation("Starting automatic cleanup of monitoring emails");
                            var deletedCount = await _exchangeMonitor.CleanupMonitoringEmailsAsync(cancellationToken);
                            _lastCleanupTime = DateTime.UtcNow;
                            _logger.LogInformation($"Automatic cleanup completed: {deletedCount} emails removed");
                        }
                        catch (Exception ex)
                        {
                            _logger.LogError(ex, "Automatic cleanup failed");
                        }
                    }
                }

                var elapsedMs = (DateTime.UtcNow - cycleStartTime).TotalMilliseconds;
                var intervalMs = _settings.Monitoring.IntervalSeconds * 1000;
                var remainingDelayMs = Math.Max(0, intervalMs - elapsedMs);

                _logger.LogInformation($"Monitoring cycle completed in {elapsedMs:F0}ms. Waiting {remainingDelayMs:F0}ms before next cycle");

                // Wait for the remaining interval
                if (remainingDelayMs > 0)
                {
                    await Task.Delay((int)remainingDelayMs, cancellationToken);
                }
            }
            catch (OperationCanceledException)
            {
                _logger.LogInformation("Monitoring loop cancelled");
                break;
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error in monitoring loop");
                _stateManager.AddError(new MonitoringError
                {
                    Timestamp = DateTime.UtcNow,
                    ErrorType = ex.GetType().Name,
                    Message = ex.Message,
                    Service = "MonitoringBackgroundService"
                });

                // Wait before retrying
                await Task.Delay(_settings.Monitoring.CheckReceiptDelayMs, cancellationToken);
            }
        }
    }
}
