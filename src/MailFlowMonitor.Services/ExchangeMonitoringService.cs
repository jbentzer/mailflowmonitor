namespace MailFlowMonitor.Services;

using MailFlowMonitor.Core.Exceptions;
using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;
using Microsoft.Extensions.Logging;
using MailKit.Net.Imap;
using MailKit.Search;
using System.Collections.Concurrent;

public class ExchangeMonitoringService : IExchangeMonitoringService
{
    private readonly ApplicationSettings _settings;
    private readonly ILogger<ExchangeMonitoringService> _logger;
    private ImapClient? _imapClient;
    private DateTime _clientLastCreated = DateTime.MinValue;
    private readonly TimeSpan _clientBindingTTL = TimeSpan.FromHours(1);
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
            var client = await GetOrCreateImapClientAsync(cancellationToken);
            var result = await SearchForEmailAsync(client, messageId, sentTime, cancellationToken);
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
            var client = await GetOrCreateImapClientAsync(cancellationToken);

            var inbox = client.Inbox;
            await inbox.OpenAsync(MailKit.FolderAccess.ReadOnly, cancellationToken);

            var searchDate = DateTime.UtcNow.AddHours(-hoursBack);
            var uids = await inbox.SearchAsync(SearchQuery.SentSince(searchDate), cancellationToken);

            var items = new List<EmailItem>();
            foreach (var uid in uids.Skip(Math.Max(0, uids.Count - maxResults)))
            {
                try
                {
                    var msg = await inbox.GetMessageAsync(uid, cancellationToken);
                    items.Add(new EmailItem
                    {
                        MessageId = uid.ToString(),
                        SentTime = msg.Date.UtcDateTime,
                        ReceivedTime = msg.Date.UtcDateTime,
                        Status = "received"
                    });
                }
                catch (Exception ex)
                {
                    _logger.LogWarning(ex, $"Failed to fetch message with UID {uid}");
                }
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
            var client = await GetOrCreateImapClientAsync(cancellationToken);
            if (!client.IsConnected)
            {
                _logger.LogWarning("IMAP client is not connected");
                return false;
            }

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

    private async Task<ImapClient> GetOrCreateImapClientAsync(CancellationToken cancellationToken)
    {
        _lock.EnterReadLock();
        try
        {
            if (_imapClient != null && _imapClient.IsConnected && DateTime.UtcNow - _clientLastCreated < _clientBindingTTL)
                return _imapClient;
        }
        finally
        {
            _lock.ExitReadLock();
        }

        _lock.EnterWriteLock();
        try
        {
            if (_imapClient != null && _imapClient.IsConnected && DateTime.UtcNow - _clientLastCreated < _clientBindingTTL)
                return _imapClient;

            _imapClient = new ImapClient();

            // Parse Exchange server URL to get host and port
            var uri = new Uri(_settings.Exchange.ServerUrl);
            var host = uri.Host;
            var port = uri.Port > 0 ? uri.Port : 993; // Default IMAP SSL port

            await _imapClient.ConnectAsync(host, port, MailKit.Security.SecureSocketOptions.SslOnConnect, cancellationToken);
            await _imapClient.AuthenticateAsync(_settings.Exchange.Username, _settings.Exchange.Password, cancellationToken);

            _clientLastCreated = DateTime.UtcNow;
            _logger.LogInformation("Created new IMAP client connection");
            return _imapClient;
        }
        catch (Exception ex)
        {
            throw new ExchangeException("Failed to create IMAP connection", ex);
        }
        finally
        {
            _lock.ExitWriteLock();
        }
    }

    private async Task<EmailReceiveResult> SearchForEmailAsync(
        ImapClient client,
        string messageId,
        DateTime sentTime,
        CancellationToken cancellationToken)
    {
        var inbox = client.Inbox;
        await inbox.OpenAsync(MailKit.FolderAccess.ReadOnly, cancellationToken);

        var searchStart = sentTime.AddMinutes(-5);
        var searchQuery = MailKit.Search.SearchQuery.SentSince(searchStart)
            .And(MailKit.Search.SearchQuery.SubjectContains(messageId.Split('-').Last()));

        var uids = await inbox.SearchAsync(searchQuery, cancellationToken);

        if (uids.Count == 0)
        {
            return new EmailReceiveResult
            {
                MessageId = messageId,
                Status = "not_found",
                Error = "Email not found in mailbox"
            };
        }

        var uid = uids[0];
        var message = await inbox.GetMessageAsync(uid, cancellationToken);

        if (message == null)
        {
            return new EmailReceiveResult
            {
                MessageId = messageId,
                Status = "error",
                Error = "Could not load email details"
            };
        }

        var receivedTime = message.Date.UtcDateTime;
        var latency = (long)(receivedTime - sentTime).TotalMilliseconds;

        return new EmailReceiveResult
        {
            MessageId = messageId,
            Timestamp = receivedTime,
            Sender = message.From?.ToString() ?? "unknown",
            Recipient = _settings.Exchange.MailboxEmail,
            Subject = message.Subject ?? "No Subject",
            Status = "received",
            LatencyMs = latency,
            ExchangeItemId = uid.ToString()
        };
    }
}
