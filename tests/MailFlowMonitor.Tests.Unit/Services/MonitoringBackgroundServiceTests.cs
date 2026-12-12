namespace MailFlowMonitor.Tests.Unit.Services;

using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;
using MailFlowMonitor.Services;
using Microsoft.Extensions.Logging;
using Moq;
using Xunit;

public class MonitoringBackgroundServiceTests
{
    private readonly Mock<ILogger<MonitoringBackgroundService>> _loggerMock;
    private readonly Mock<IEmailSenderService> _emailSenderMock;
    private readonly Mock<IExchangeMonitoringService> _exchangeMonitorMock;
    private readonly Mock<IStateManager> _stateManagerMock;
    private readonly ApplicationSettings _settings;
    private readonly MonitoringBackgroundService _service;

    public MonitoringBackgroundServiceTests()
    {
        _loggerMock = new Mock<ILogger<MonitoringBackgroundService>>();
        _emailSenderMock = new Mock<IEmailSenderService>();
        _exchangeMonitorMock = new Mock<IExchangeMonitoringService>();
        _stateManagerMock = new Mock<IStateManager>();

        _settings = new ApplicationSettings
        {
            Monitoring = new MonitoringSettings
            {
                IntervalSeconds = 300,
                AutoStart = false
            }
        };

        _service = new MonitoringBackgroundService(
            _settings,
            _emailSenderMock.Object,
            _exchangeMonitorMock.Object,
            _stateManagerMock.Object,
            _loggerMock.Object);
    }

    [Fact]
    public void IsRunning_InitiallyFalse()
    {
        Assert.False(_service.IsRunning);
    }

    [Fact]
    public void IsPaused_InitiallyFalse()
    {
        Assert.False(_service.IsPaused);
    }

    [Fact]
    public async Task StartAsync_SetsIsRunningTrue()
    {
        using var cts = new CancellationTokenSource();
        cts.CancelAfter(100);

        try
        {
            await _service.StartAsync(cts.Token);
        }
        catch (OperationCanceledException)
        {
            // Expected
        }

        await Task.Delay(50);
        Assert.True(_service.IsRunning);
    }

    [Fact]
    public async Task StopAsync_SetsIsRunningFalse()
    {
        using var cts = new CancellationTokenSource();

        await _service.StartAsync(cts.Token);
        await Task.Delay(50);
        await _service.StopAsync(CancellationToken.None);

        Assert.False(_service.IsRunning);
    }

    [Fact]
    public async Task PauseAsync_SetsPausedTrue()
    {
        using var cts = new CancellationTokenSource();
        await _service.StartAsync(cts.Token);
        await Task.Delay(50);

        await _service.PauseAsync(CancellationToken.None);

        Assert.True(_service.IsPaused);
    }

    [Fact]
    public async Task ResumeAsync_SetsPausedFalse()
    {
        using var cts = new CancellationTokenSource();
        await _service.StartAsync(cts.Token);
        await Task.Delay(50);

        await _service.PauseAsync(CancellationToken.None);
        Assert.True(_service.IsPaused);

        await _service.ResumeAsync(CancellationToken.None);
        Assert.False(_service.IsPaused);
    }

    [Fact]
    public async Task StartAsync_CalledWhenAlreadyRunning_LogsWarning()
    {
        using var cts = new CancellationTokenSource();
        await _service.StartAsync(cts.Token);
        await Task.Delay(50);

        await _service.StartAsync(CancellationToken.None);

#pragma warning disable CS8602, CS8620
        _loggerMock.Verify(
            x => x.Log(
                LogLevel.Warning,
                It.IsAny<EventId>(),
                It.Is<It.IsAnyType>((v, t) => v.ToString().Contains("already running")),
                It.IsAny<Exception>(),
                It.IsAny<Func<It.IsAnyType, Exception, string>>()),
            Times.Once);
#pragma warning restore CS8602, CS8620
    }

    [Fact]
    public async Task StopAsync_CalledWhenNotRunning_LogsWarning()
    {
        await _service.StopAsync(CancellationToken.None);

#pragma warning disable CS8602, CS8620
        _loggerMock.Verify(
            x => x.Log(
                LogLevel.Warning,
                It.IsAny<EventId>(),
                It.Is<It.IsAnyType>((v, t) => v.ToString().Contains("not running")),
                It.IsAny<Exception>(),
                It.IsAny<Func<It.IsAnyType, Exception, string>>()),
            Times.Once);
#pragma warning restore CS8602, CS8620
    }

    [Fact]
    public async Task StartAsync_CallsSetStatusMonitoring()
    {
        using var cts = new CancellationTokenSource();
        cts.CancelAfter(100);

        try
        {
            await _service.StartAsync(cts.Token);
        }
        catch (OperationCanceledException)
        {
            // Expected
        }

        await Task.Delay(50);
        _stateManagerMock.Verify(
            x => x.SetStatus(MonitoringStatus.Monitoring),
            Times.Once);
    }

    [Fact]
    public async Task StopAsync_CallsSetStatusStopped()
    {
        using var cts = new CancellationTokenSource();
        await _service.StartAsync(cts.Token);
        await Task.Delay(50);

        await _service.StopAsync(CancellationToken.None);

        _stateManagerMock.Verify(
            x => x.SetStatus(MonitoringStatus.Stopped),
            Times.Once);
    }

    [Fact]
    public async Task PauseAsync_CallsSetStatusPaused()
    {
        using var cts = new CancellationTokenSource();
        await _service.StartAsync(cts.Token);
        await Task.Delay(50);

        await _service.PauseAsync(CancellationToken.None);

        _stateManagerMock.Verify(
            x => x.SetStatus(MonitoringStatus.Paused),
            Times.Once);
    }

    [Fact]
    public async Task ResumeAsync_CallsSetStatusMonitoring()
    {
        using var cts = new CancellationTokenSource();
        await _service.StartAsync(cts.Token);
        await Task.Delay(50);

        await _service.PauseAsync(CancellationToken.None);
        await _service.ResumeAsync(CancellationToken.None);

        _stateManagerMock.Verify(
            x => x.SetStatus(MonitoringStatus.Monitoring),
            Times.AtLeastOnce);
    }

    [Fact]
    public async Task Monitoring_CallsSendEmailService()
    {
        var sendResult = new EmailSendResult { MessageId = "msg-001", Status = "sent" };
        _emailSenderMock.Setup(x => x.SendTestEmailAsync(null, null, It.IsAny<CancellationToken>()))
            .ReturnsAsync(sendResult);

        using var cts = new CancellationTokenSource();
        cts.CancelAfter(500);

        try
        {
            await _service.StartAsync(cts.Token);
        }
        catch (OperationCanceledException)
        {
            // Expected
        }

        await Task.Delay(100);

        _emailSenderMock.Verify(
            x => x.SendTestEmailAsync(null, null, It.IsAny<CancellationToken>()),
            Times.AtLeastOnce);
    }

    [Fact]
    public async Task Monitoring_RecordsSentEmail()
    {
        var sendResult = new EmailSendResult { MessageId = "msg-001", Status = "sent" };
        _emailSenderMock.Setup(x => x.SendTestEmailAsync(null, null, It.IsAny<CancellationToken>()))
            .ReturnsAsync(sendResult);

        using var cts = new CancellationTokenSource();
        cts.CancelAfter(500);

        try
        {
            await _service.StartAsync(cts.Token);
        }
        catch (OperationCanceledException)
        {
            // Expected
        }

        await Task.Delay(100);

        _stateManagerMock.Verify(
            x => x.RecordSentEmail(It.IsAny<EmailSendResult>()),
            Times.AtLeastOnce);
    }
}
