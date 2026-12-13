namespace MailFlowMonitor.Services;

using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;
using Microsoft.Extensions.Logging;
using System.Collections.Concurrent;

public class StateManager : IStateManager
{
    private readonly ILogger<StateManager> _logger;
    private readonly ReaderWriterLockSlim _lock = new();
    private MonitoringState _state = new();

    public StateManager(ILogger<StateManager> logger)
    {
        _logger = logger ?? throw new ArgumentNullException(nameof(logger));
        Initialize();
    }

    public void Initialize()
    {
        _lock.EnterWriteLock();
        try
        {
            _state = new MonitoringState
            {
                Status = MonitoringStatus.Stopped,
                StartTime = DateTime.UtcNow,
                RecentErrors = new(),
                TotalEmailsSent = 0,
                TotalEmailsReceived = 0
            };
            _logger.LogInformation("State manager initialized");
        }
        finally
        {
            _lock.ExitWriteLock();
        }
    }

    public MonitoringState GetCurrentState()
    {
        _lock.EnterReadLock();
        try
        {
            return new MonitoringState
            {
                Status = _state.Status,
                StartTime = _state.StartTime,
                LastSentEmail = _state.LastSentEmail,
                LastReceivedEmail = _state.LastReceivedEmail,
                RecentErrors = new List<MonitoringError>(_state.RecentErrors),
                TotalEmailsSent = _state.TotalEmailsSent,
                TotalEmailsReceived = _state.TotalEmailsReceived,
                LastCheckTime = _state.LastCheckTime,
                LastCycleSuccessful = _state.LastCycleSuccessful,
                LastCycleTime = _state.LastCycleTime
            };
        }
        finally
        {
            _lock.ExitReadLock();
        }
    }

    public void SetStatus(MonitoringStatus status)
    {
        _lock.EnterWriteLock();
        try
        {
            _state.Status = status;
            _logger.LogInformation($"Monitoring status changed to {status}");
        }
        finally
        {
            _lock.ExitWriteLock();
        }
    }

    public void RecordSentEmail(EmailSendResult result)
    {
        _lock.EnterWriteLock();
        try
        {
            _state.LastSentEmail = result;
            if (result.Status == "sent")
                _state.TotalEmailsSent++;
            _state.LastCheckTime = DateTime.UtcNow;
        }
        finally
        {
            _lock.ExitWriteLock();
        }
    }

    public void RecordReceivedEmail(EmailReceiveResult result)
    {
        _lock.EnterWriteLock();
        try
        {
            _state.LastReceivedEmail = result;
            if (result.Status == "received")
                _state.TotalEmailsReceived++;
            _state.LastCheckTime = DateTime.UtcNow;
        }
        finally
        {
            _lock.ExitWriteLock();
        }
    }

    public void AddError(MonitoringError error)
    {
        _lock.EnterWriteLock();
        try
        {
            _state.RecentErrors.Insert(0, error);
            if (_state.RecentErrors.Count > 50)
                _state.RecentErrors.RemoveAt(_state.RecentErrors.Count - 1);
            _logger.LogWarning($"Error recorded: {error.ErrorType} - {error.Message}");
        }
        finally
        {
            _lock.ExitWriteLock();
        }
    }

    public void ClearErrors()
    {
        _lock.EnterWriteLock();
        try
        {
            _state.RecentErrors.Clear();
            _logger.LogInformation("Error history cleared");
        }
        finally
        {
            _lock.ExitWriteLock();
        }
    }

    public void RecordCycleCompletion(bool successful)
    {
        _lock.EnterWriteLock();
        try
        {
            _state.LastCycleSuccessful = successful;
            _state.LastCycleTime = DateTime.UtcNow;
            _logger.LogInformation($"Monitoring cycle completed: {(successful ? "SUCCESS" : "FAILED")}");
        }
        finally
        {
            _lock.ExitWriteLock();
        }
    }
}
