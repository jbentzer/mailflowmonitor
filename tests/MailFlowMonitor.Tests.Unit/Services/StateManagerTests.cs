namespace MailFlowMonitor.Tests.Unit.Services;

using MailFlowMonitor.Core.Models;
using MailFlowMonitor.Services;
using Microsoft.Extensions.Logging;
using Moq;
using Xunit;

public class StateManagerTests
{
    private readonly Mock<ILogger<StateManager>> _loggerMock;
    private readonly StateManager _manager;

    public StateManagerTests()
    {
        _loggerMock = new Mock<ILogger<StateManager>>();
        _manager = new StateManager(_loggerMock.Object);
    }

    [Fact]
    public void Initialize_SetsInitialState()
    {
        var state = _manager.GetCurrentState();

        Assert.NotNull(state);
        Assert.Equal(MonitoringStatus.Stopped, state.Status);
        Assert.Equal(0, state.TotalEmailsSent);
        Assert.Equal(0, state.TotalEmailsReceived);
        Assert.Empty(state.RecentErrors);
    }

    [Fact]
    public void SetStatus_ChangesMonitoringStatus()
    {
        _manager.SetStatus(MonitoringStatus.Monitoring);
        var state = _manager.GetCurrentState();

        Assert.Equal(MonitoringStatus.Monitoring, state.Status);
    }

    [Fact]
    public void RecordSentEmail_IncrementsTotalCount()
    {
        var result = new EmailSendResult
        {
            MessageId = "msg-001",
            Status = "sent",
            Timestamp = DateTime.UtcNow
        };

        _manager.RecordSentEmail(result);
        var state = _manager.GetCurrentState();

        Assert.Equal(1, state.TotalEmailsSent);
        Assert.NotNull(state.LastSentEmail);
        Assert.Equal("msg-001", state.LastSentEmail.MessageId);
    }

    [Fact]
    public void RecordSentEmail_DoesNotIncrementForFailedEmail()
    {
        var result = new EmailSendResult
        {
            MessageId = "msg-001",
            Status = "failed",
            Timestamp = DateTime.UtcNow
        };

        _manager.RecordSentEmail(result);
        var state = _manager.GetCurrentState();

        Assert.Equal(0, state.TotalEmailsSent);
    }

    [Fact]
    public void RecordReceivedEmail_IncrementsTotalCount()
    {
        var result = new EmailReceiveResult
        {
            MessageId = "msg-001",
            Status = "received",
            Timestamp = DateTime.UtcNow
        };

        _manager.RecordReceivedEmail(result);
        var state = _manager.GetCurrentState();

        Assert.Equal(1, state.TotalEmailsReceived);
        Assert.NotNull(state.LastReceivedEmail);
        Assert.Equal("msg-001", state.LastReceivedEmail.MessageId);
    }

    [Fact]
    public void AddError_AddsErrorToHistory()
    {
        var error = new MonitoringError
        {
            Timestamp = DateTime.UtcNow,
            ErrorType = "SmtpException",
            Message = "Connection timeout",
            Service = "EmailSender"
        };

        _manager.AddError(error);
        var state = _manager.GetCurrentState();

        Assert.NotEmpty(state.RecentErrors);
        Assert.Equal("SmtpException", state.RecentErrors[0].ErrorType);
    }

    [Fact]
    public void AddError_MaintainsErrorHistoryLimit()
    {
        for (int i = 0; i < 60; i++)
        {
            _manager.AddError(new MonitoringError
            {
                Timestamp = DateTime.UtcNow,
                ErrorType = $"Error{i}",
                Message = $"Message{i}",
                Service = "Test"
            });
        }

        var state = _manager.GetCurrentState();

        Assert.Equal(50, state.RecentErrors.Count);
    }

    [Fact]
    public void ClearErrors_RemovesAllErrors()
    {
        _manager.AddError(new MonitoringError
        {
            Timestamp = DateTime.UtcNow,
            ErrorType = "TestError",
            Message = "Test",
            Service = "Test"
        });

        _manager.ClearErrors();
        var state = _manager.GetCurrentState();

        Assert.Empty(state.RecentErrors);
    }

    [Fact]
    public void GetCurrentState_ReturnsIndependentCopy()
    {
        var result = new EmailSendResult { MessageId = "msg-001", Status = "sent" };
        _manager.RecordSentEmail(result);

        var state1 = _manager.GetCurrentState();
        var state2 = _manager.GetCurrentState();

        Assert.NotSame(state1, state2);
        Assert.Equal(state1.TotalEmailsSent, state2.TotalEmailsSent);
    }

    [Fact]
    public void MultipleOperations_MaintainConsistentState()
    {
        // Record sent email
        _manager.RecordSentEmail(new EmailSendResult
        {
            MessageId = "msg-001",
            Status = "sent"
        });

        // Record received email
        _manager.RecordReceivedEmail(new EmailReceiveResult
        {
            MessageId = "msg-001",
            Status = "received"
        });

        // Change status
        _manager.SetStatus(MonitoringStatus.Monitoring);

        // Add error
        _manager.AddError(new MonitoringError
        {
            ErrorType = "TestError",
            Message = "Test",
            Service = "Test"
        });

        var state = _manager.GetCurrentState();

        Assert.Equal(MonitoringStatus.Monitoring, state.Status);
        Assert.Equal(1, state.TotalEmailsSent);
        Assert.Equal(1, state.TotalEmailsReceived);
        Assert.NotEmpty(state.RecentErrors);
    }
}
