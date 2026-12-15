namespace MailFlowMonitor.Api.Controllers;

using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.Extensions.Logging;

[ApiController]
[Route("api")]
[Authorize]
public class StatusController : ControllerBase
{
    private readonly IStateManager _stateManager;
    private readonly IMonitoringService _monitoringService;
    private readonly ApplicationSettings _settings;
    private readonly ILogger<StatusController> _logger;

    public StatusController(
        IStateManager stateManager,
        IMonitoringService monitoringService,
        ApplicationSettings settings,
        ILogger<StatusController> logger)
    {
        _stateManager = stateManager ?? throw new ArgumentNullException(nameof(stateManager));
        _monitoringService = monitoringService ?? throw new ArgumentNullException(nameof(monitoringService));
        _settings = settings ?? throw new ArgumentNullException(nameof(settings));
        _logger = logger ?? throw new ArgumentNullException(nameof(logger));
    }

    [HttpGet("health")]
    [AllowAnonymous]
    public IActionResult GetHealth()
    {
        var state = _stateManager.GetCurrentState();
        return Ok(new HealthCheckResponse
        {
            Status = state.Status == MonitoringStatus.Monitoring ? "healthy" : "degraded",
            Timestamp = DateTime.UtcNow,
            Details = $"Monitoring: {state.Status}, Sent: {state.TotalEmailsSent}, Received: {state.TotalEmailsReceived}"
        });
    }

    [HttpGet("status")]
    public IActionResult GetStatus()
    {
        var state = _stateManager.GetCurrentState();
        var uptime = DateTime.UtcNow - state.StartTime;

        return Ok(new
        {
            applicationName = _settings.ApplicationName,
            applicationVersion = _settings.ApplicationVersion,
            isMonitoring = _monitoringService.IsRunning,
            startTime = state.StartTime,
            uptime = $"{uptime.Hours:D2}:{uptime.Minutes:D2}:{uptime.Seconds:D2}",
            lastHealthCheck = DateTime.UtcNow,
            monitoringIntervalSeconds = _settings.Monitoring.IntervalSeconds,
            totalEmailsSent = state.TotalEmailsSent,
            totalEmailsReceived = state.TotalEmailsReceived,
            deliverySuccessRate = state.TotalEmailsSent > 0 ? (double)state.TotalEmailsReceived / state.TotalEmailsSent : 0,
            lastSentEmail = state.LastSentEmail,
            lastReceivedEmail = state.LastReceivedEmail,
            recentErrors = state.RecentErrors.Take(10),
            health = state.Status == MonitoringStatus.Monitoring ? "healthy" : "degraded"
        });
    }

    [HttpGet("monitor/last-cycle")]
    [AllowAnonymous]
    public IActionResult GetLastCycleStatus()
    {
        var state = _stateManager.GetCurrentState();

        return Ok(new
        {
            successful = state.LastCycleSuccessful,
            timestamp = state.LastCycleTime,
            lastSentEmailTimestamp = state.LastSentEmail?.Timestamp,
            lastSentEmailId = state.LastSentEmail?.MessageId,
            lastReceivedEmailTimestamp = state.LastReceivedEmail?.Timestamp,
            lastReceivedEmailId = state.LastReceivedEmail?.MessageId,
            status = state.LastCycleSuccessful ? "success" : "failed"
        });
    }
}

[ApiController]
[Route("api/email")]
[Authorize]
public class EmailController : ControllerBase
{
    private readonly IStateManager _stateManager;
    private readonly ILogger<EmailController> _logger;

    public EmailController(IStateManager stateManager, ILogger<EmailController> logger)
    {
        _stateManager = stateManager ?? throw new ArgumentNullException(nameof(stateManager));
        _logger = logger ?? throw new ArgumentNullException(nameof(logger));
    }

    [HttpGet("sent")]
    public IActionResult GetLastSentEmail()
    {
        var state = _stateManager.GetCurrentState();
        if (state.LastSentEmail == null)
            return NotFound(new { error = "No emails sent yet" });

        return Ok(state.LastSentEmail);
    }

    [HttpGet("received")]
    public IActionResult GetLastReceivedEmail()
    {
        var state = _stateManager.GetCurrentState();
        if (state.LastReceivedEmail == null)
            return NotFound(new { error = "No emails received yet" });

        return Ok(state.LastReceivedEmail);
    }

    [HttpGet("history")]
    public IActionResult GetEmailHistory(
        [FromQuery] int limit = 10,
        [FromQuery] int offset = 0,
        [FromQuery] string type = "all")
    {
        limit = Math.Min(Math.Max(limit, 1), 100);
        offset = Math.Max(offset, 0);

        var state = _stateManager.GetCurrentState();
        var emails = new List<object>();

        if (state.LastSentEmail != null)
        {
            emails.Add(new { type = "sent", timestamp = state.LastSentEmail.Timestamp, data = state.LastSentEmail });
        }

        if (state.LastReceivedEmail != null)
        {
            emails.Add(new { type = "received", timestamp = state.LastReceivedEmail.Timestamp, data = state.LastReceivedEmail });
        }

        return Ok(new
        {
            totalCount = emails.Count,
            records = emails.OrderByDescending(e => ((dynamic)e).timestamp).Skip(offset).Take(limit)
        });
    }
}

[ApiController]
[Route("api/monitor")]
[Authorize]
public class MonitorController : ControllerBase
{
    private readonly IMonitoringService _monitoringService;
    private readonly IStateManager _stateManager;
    private readonly IEmailSenderService _emailSender;
    private readonly IExchangeMonitoringService _exchangeMonitor;
    private readonly ILogger<MonitorController> _logger;

    public MonitorController(
        IMonitoringService monitoringService,
        IStateManager stateManager,
        IEmailSenderService emailSender,
        IExchangeMonitoringService exchangeMonitor,
        ILogger<MonitorController> logger)
    {
        _monitoringService = monitoringService ?? throw new ArgumentNullException(nameof(monitoringService));
        _stateManager = stateManager ?? throw new ArgumentNullException(nameof(stateManager));
        _emailSender = emailSender ?? throw new ArgumentNullException(nameof(emailSender));
        _exchangeMonitor = exchangeMonitor ?? throw new ArgumentNullException(nameof(exchangeMonitor));
        _logger = logger ?? throw new ArgumentNullException(nameof(logger));
    }

    [HttpPost("start")]
    public async Task<IActionResult> Start(CancellationToken cancellationToken)
    {
        if (_monitoringService.IsRunning)
            return Conflict(new { error = "Monitoring is already running" });

        await _monitoringService.StartAsync(cancellationToken);
        var state = _stateManager.GetCurrentState();

        return Ok(new
        {
            status = "monitoring",
            message = "Monitoring service started",
            startTime = state.StartTime,
            intervalSeconds = state.TotalEmailsSent // This will show the interval from settings
        });
    }

    [HttpPost("stop")]
    public async Task<IActionResult> Stop(CancellationToken cancellationToken)
    {
        if (!_monitoringService.IsRunning)
            return Conflict(new { error = "Monitoring is not running" });

        await _monitoringService.StopAsync(cancellationToken);
        var state = _stateManager.GetCurrentState();

        return Ok(new
        {
            status = "stopped",
            message = "Monitoring service stopped",
            stopTime = DateTime.UtcNow,
            lastCheckTime = state.LastCheckTime
        });
    }

    [HttpPost("pause")]
    public async Task<IActionResult> Pause(CancellationToken cancellationToken)
    {
        if (!_monitoringService.IsRunning)
            return Conflict(new { error = "Monitoring is not running" });

        await _monitoringService.PauseAsync(cancellationToken);

        return Ok(new
        {
            status = "paused",
            message = "Monitoring paused",
            pauseTime = DateTime.UtcNow
        });
    }

    [HttpPost("resume")]
    public async Task<IActionResult> Resume(CancellationToken cancellationToken)
    {
        if (!_monitoringService.IsRunning)
            return Conflict(new { error = "Monitoring is not running" });

        await _monitoringService.ResumeAsync(cancellationToken);

        return Ok(new
        {
            status = "monitoring",
            message = "Monitoring resumed",
            resumeTime = DateTime.UtcNow
        });
    }

    [HttpGet("status")]
    public IActionResult GetMonitorStatus()
    {
        var state = _stateManager.GetCurrentState();

        return Ok(new
        {
            isMonitoring = _monitoringService.IsRunning,
            isPaused = _monitoringService.IsPaused,
            startTime = state.StartTime,
            lastCheckTime = state.LastCheckTime,
            status = state.Status.ToString()
        });
    }

    [HttpPost("test")]
    public async Task<IActionResult> SendTestEmail(
        [FromBody] EmailTestRequest? request,
        CancellationToken cancellationToken)
    {
        if (!_monitoringService.IsRunning)
            return Conflict(new { error = "Monitoring is not running" });

        try
        {
            var result = await _emailSender.SendTestEmailAsync(
                request?.Recipient,
                request?.CustomSubject,
                cancellationToken);

            _stateManager.RecordSentEmail(result);

            return Accepted(new
            {
                messageId = result.MessageId,
                status = "queued",
                message = "Test email queued for sending",
                estimatedSendTime = DateTime.UtcNow.AddSeconds(1)
            });
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Failed to queue test email");
            return StatusCode(500, new
            {
                error = "Failed to queue test email",
                details = ex.Message
            });
        }
    }

    [HttpPost("cleanup")]
    public async Task<IActionResult> CleanupMonitoringEmails(CancellationToken cancellationToken)
    {
        try
        {
            _logger.LogInformation("Starting cleanup of monitoring emails");
            var deletedCount = await _exchangeMonitor.CleanupMonitoringEmailsAsync(cancellationToken);

            return Ok(new
            {
                status = "cleanup_completed",
                message = $"Cleanup completed successfully",
                emailsDeleted = deletedCount,
                timestamp = DateTime.UtcNow
            });
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Failed to cleanup monitoring emails");
            return StatusCode(500, new
            {
                error = "Failed to cleanup monitoring emails",
                details = ex.Message
            });
        }
    }
}

public class EmailTestRequest
{
    public string? Recipient { get; set; }
    public string? CustomSubject { get; set; }
}
