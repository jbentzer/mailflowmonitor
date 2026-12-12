namespace MailFlowMonitor.Services;

using MailFlowMonitor.Core.Exceptions;
using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;
using Microsoft.Exchange.WebServices.Data;
using Microsoft.Extensions.Logging;
using System.Collections.Concurrent;
using System.Net;

public class ExchangeMonitoringService : IExchangeMonitoringService
{
    private readonly ApplicationSettings _settings;
    private readonly ILogger<ExchangeMonitoringService> _logger;
    private ExchangeService? _service;
    private DateTime _serviceLastCreated = DateTime.MinValue;
    private readonly TimeSpan _serviceBindingTTL = TimeSpan.FromHours(1);
    private readonly ReaderWriterLockSlim _lock = new();
    private readonly ConcurrentDictionary<string, (DateTime expiry, EmailReceiveResult result)> _resultCache = new();
    private readonly TimeSpan _cacheNegativeTTL = TimeSpan.FromMinutes(5);
    private readonly TimeSpan _cachePositiveTTL = TimeSpan.FromMinutes(2);

    public ExchangeMonitoringService(ApplicationSettings settings, ILogger<ExchangeMonitoringService> logger)
    {
        _settings = settings ?? throw new ArgumentNullException(nameof(settings));
        _logger = logger ?? throw new ArgumentNullException(nameof(logger));
    }

    public async Task<EmailReceiveResult> CheckForReceivedEmailAsync(
        string messageId,
        DateTime sentTime,
        CancellationToken cancellationToken = default)
    {
        var cacheKey = $"received_{messageId}";

        if (_resultCache.TryGetValue(cacheKey, out var cached) && cached.expiry > DateTime.UtcNow)
        {
            _logger.LogDebug($"Returning cached result for {messageId}");
            return cached.result;
        }

        try
        {
            var service = await GetOrCreateExchangeServiceAsync(cancellationToken);
            var result = await SearchForEmailAsync(service, messageId, sentTime, cancellationToken);
            var ttl = result.Status == "received" ? _cachePositiveTTL : _cacheNegativeTTL;
            _resultCache[cacheKey] = (DateTime.UtcNow.Add(ttl), result);
            return result;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, $"Failed to check for received email: {messageId}");
            return new EmailReceiveResult
            {
                MessageId = messageId,
                Status = "error",
                Error = ex.Message,
                ExceptionDetails = ex.ToString()
            };
        }
    }

    public async Task<IEnumerable<EmailItem>> GetRecentEmailsAsync(
        int hoursBack = 24,
        int maxResults = 100,
        CancellationToken cancellationToken = default)
    {
        try
        {
            var service = await GetOrCreateExchangeServiceAsync(cancellationToken);
            var items = new List<EmailItem>();
            var folder = Folder.Bind(service, WellKnownFolderName.Inbox);
            var searchFilter = new SearchFilter.IsGreaterThan(
                ItemSchema.DateTimeCreated,
                DateTime.UtcNow.AddHours(-hoursBack));
            var itemView = new ItemView(maxResults);
            var findResults = folder.FindItems(searchFilter, itemView);

            foreach (var item in findResults.OfType<EmailMessage>())
            {
                items.Add(new EmailItem
                {
                    MessageId = item.Id.ToString(),
                    SentTime = item.DateTimeSent,
                    ReceivedTime = item.DateTimeReceived,
                    Status = "received"
                });
            }

            _logger.LogInformation($"Found {items.Count} recent emails in past {hoursBack} hours");
            return items;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Failed to retrieve recent emails");
            return Enumerable.Empty<EmailItem>();
        }
    }

    public async Task<bool> TestConnectivityAsync(CancellationToken cancellationToken = default)
    {
        try
        {
            var service = await GetOrCreateExchangeServiceAsync(cancellationToken);
            Folder.Bind(service, WellKnownFolderName.Inbox);
            _logger.LogInformation("Exchange connectivity test successful");
            return true;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Exchange connectivity test failed");
            return false;
        }
    }

    public void ClearCache()
    {
        _resultCache.Clear();
        _logger.LogInformation("Cache cleared");
    }

    private async Task<ExchangeService> GetOrCreateExchangeServiceAsync(CancellationToken cancellationToken)
    {
        _lock.EnterReadLock();
        try
        {
            if (_service != null && DateTime.UtcNow - _serviceLastCreated < _serviceBindingTTL)
                return _service;
        }
        finally
        {
            _lock.ExitReadLock();
        }

        _lock.EnterWriteLock();
        try
        {
            if (_service != null && DateTime.UtcNow - _serviceLastCreated < _serviceBindingTTL)
                return _service;

            var exchangeVersion = Enum.Parse<ExchangeVersion>(_settings.Exchange.ExchangeVersion, true);
            _service = new ExchangeService(exchangeVersion)
            {
                Url = new Uri(_settings.Exchange.ServerUrl),
                Credentials = new WebCredentials(_settings.Exchange.Username, _settings.Exchange.Password),
                Timeout = _settings.Exchange.TimeoutSeconds * 1000
            };

            if (!_settings.Exchange.VerifyCertificate)
            {
                ServicePointManager.ServerCertificateValidationCallback += (sender, certificate, chain, sslPolicyErrors) => true;
            }

            _serviceLastCreated = DateTime.UtcNow;
            _logger.LogInformation("Created new ExchangeService connection");
            return _service;
        }
        catch (Exception ex)
        {
            throw new ExchangeException("Failed to create Exchange service", ex);
        }
        finally
        {
            _lock.ExitWriteLock();
        }
    }

    private async Task<EmailReceiveResult> SearchForEmailAsync(
        ExchangeService service,
        string messageId,
        DateTime sentTime,
        CancellationToken cancellationToken)
    {
        var folder = Folder.Bind(service, WellKnownFolderName.Inbox);
        var searchStart = sentTime.AddMinutes(-5);
        var searchFilter = new SearchFilter.SearchFilterCollection(LogicalOperator.And)
        {
            new SearchFilter.IsGreaterThanOrEqualTo(ItemSchema.DateTimeCreated, searchStart),
            new SearchFilter.ContainsSubstring(ItemSchema.Subject, messageId.Split('-').Last())
        };
        var itemView = new ItemView(10);
        var findResults = folder.FindItems(searchFilter, itemView);

        if (!findResults.Any())
        {
            return new EmailReceiveResult
            {
                MessageId = messageId,
                Status = "not_found",
                Error = "Email not found in mailbox"
            };
        }

        var emailMessage = findResults.FirstOrDefault() as EmailMessage;
        if (emailMessage == null)
        {
            return new EmailReceiveResult
            {
                MessageId = messageId,
                Status = "error",
                Error = "Could not load email details"
            };
        }

        var receivedTime = emailMessage.DateTimeReceived;
        var latency = (long)(receivedTime - sentTime).TotalMilliseconds;

        return new EmailReceiveResult
        {
            MessageId = messageId,
            Timestamp = receivedTime,
            Sender = emailMessage.From?.Address ?? "unknown",
            Recipient = _settings.Exchange.MailboxEmail,
            Subject = emailMessage.Subject ?? "No Subject",
            Status = "received",
            LatencyMs = latency,
            ExchangeItemId = emailMessage.Id.ToString()
        };
    }
}
