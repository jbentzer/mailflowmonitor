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

    public async Task<bool> DeleteEmailAsync(string exchangeItemId, CancellationToken cancellationToken = default)
    {
        try
        {
            if (!uint.TryParse(exchangeItemId, out var uidValue))
            {
                _logger.LogWarning($"Could not parse exchangeItemId as UID: {exchangeItemId}");
                return false;
            }

            var client = await GetOrCreateImapClientAsync(cancellationToken);
            var inbox = client.Inbox;
            await inbox.OpenAsync(MailKit.FolderAccess.ReadWrite, cancellationToken);

            _logger.LogDebug($"Attempting to delete email UID {uidValue}");

            var uid = new MailKit.UniqueId(uidValue);
            await inbox.StoreAsync(uid, new MailKit.StoreFlagsRequest(MailKit.StoreAction.Add, MailKit.MessageFlags.Deleted) { Silent = true }, cancellationToken);
            var expunged = await ExpungeFlaggedAsync(client, inbox, new[] { uid }, cancellationToken);

            ClearCache();
            return expunged;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, $"Failed to process deletion for email {exchangeItemId}");
            return false;
        }
    }

    /// <summary>
    /// Expunges the given messages, which must already be flagged \Deleted. With UIDPLUS only
    /// those messages are expunged. Without it, a plain expunge would purge every \Deleted
    /// message in the inbox, so that happens only when AllowFullExpungeFallback is enabled.
    /// Returns false if the messages were left flagged but not expunged.
    /// </summary>
    private async Task<bool> ExpungeFlaggedAsync(MailKit.Net.Imap.ImapClient client, MailKit.IMailFolder folder, IList<MailKit.UniqueId> uids, CancellationToken cancellationToken)
    {
        if (client.Capabilities.HasFlag(MailKit.Net.Imap.ImapCapabilities.UidPlus))
        {
            await folder.ExpungeAsync(uids, cancellationToken);
            return true;
        }

        if (_settings.Monitoring.AllowFullExpungeFallback)
        {
            _logger.LogWarning($"Server lacks UIDPLUS; expunging all messages flagged as deleted to remove {uids.Count} email(s)");
            await folder.ExpungeAsync(cancellationToken);
            return true;
        }

        _logger.LogWarning($"Server lacks UIDPLUS and AllowFullExpungeFallback is disabled; {uids.Count} email(s) flagged as deleted but not expunged");
        return false;
    }

    public async Task<int> CleanupMonitoringEmailsAsync(CancellationToken cancellationToken = default)
    {
        try
        {
            var client = await GetOrCreateImapClientAsync(cancellationToken);
            var inbox = client.Inbox;
            await inbox.OpenAsync(MailKit.FolderAccess.ReadWrite, cancellationToken);

            var subjectPrefix = _settings.Email.SubjectPrefix;
            var searchQuery = MailKit.Search.SearchQuery.SubjectContains(subjectPrefix);
            var allUids = await inbox.SearchAsync(searchQuery, cancellationToken);

            if (allUids.Count == 0)
            {
                _logger.LogInformation($"No monitoring emails found with subject prefix '{subjectPrefix}'");
                return 0;
            }

            var maxEmails = _settings.Monitoring.MaxEmailsPerCleanup;
            var emailsToDelete = allUids.Count > maxEmails ? allUids.Take(maxEmails).ToList() : allUids.ToList();

            _logger.LogInformation($"Found {allUids.Count} monitoring emails, deleting {emailsToDelete.Count} (max: {maxEmails})");

            await inbox.StoreAsync(emailsToDelete, new MailKit.StoreFlagsRequest(MailKit.StoreAction.Add, MailKit.MessageFlags.Deleted) { Silent = true }, cancellationToken);
            var expunged = await ExpungeFlaggedAsync(client, inbox, emailsToDelete, cancellationToken);

            ClearCache();

            if (!expunged)
            {
                _logger.LogWarning($"Cleanup flagged {emailsToDelete.Count} emails as deleted but did not expunge them");
                return 0;
            }

            var deletedCount = emailsToDelete.Count;
            var remainingEmails = allUids.Count - deletedCount;
            if (remainingEmails > 0)
            {
                _logger.LogInformation($"Cleanup completed: {deletedCount} emails deleted, {remainingEmails} remaining (will cleanup in next cycle)");
            }
            else
            {
                _logger.LogInformation($"Cleanup completed: {deletedCount} emails deleted, all monitoring emails removed");
            }

            return deletedCount;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Failed to cleanup monitoring emails");
            return 0;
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
        ImapClient? clientToConnect = null;
        try
        {
            if (_imapClient != null && _imapClient.IsConnected && DateTime.UtcNow - _clientLastCreated < _clientBindingTTL)
                return _imapClient;

            clientToConnect = new ImapClient();
        }
        finally
        {
            _lock.ExitWriteLock();
        }

        // Perform async operations outside the lock
        try
        {
            // Parse Exchange server URL to get host and port
            string host;
            int port = 993; // Default IMAP SSL port

            // Handle both full URI and hostname formats
            if (_settings.Exchange.ServerUrl.Contains("://"))
            {
                var uri = new Uri(_settings.Exchange.ServerUrl);
                host = uri.Host;
                if (uri.Port > 0)
                    port = uri.Port;
            }
            else
            {
                // Plain hostname or hostname:port format
                if (_settings.Exchange.ServerUrl.Contains(":"))
                {
                    var parts = _settings.Exchange.ServerUrl.Split(':');
                    host = parts[0];
                    if (int.TryParse(parts[1], out var customPort))
                        port = customPort;
                }
                else
                {
                    host = _settings.Exchange.ServerUrl;
                }
            }

            await clientToConnect.ConnectAsync(host, port, MailKit.Security.SecureSocketOptions.SslOnConnect, cancellationToken);
            await clientToConnect.AuthenticateAsync(_settings.Exchange.Username, _settings.Exchange.Password, cancellationToken);

            // Store the connected client back in the write lock
            _lock.EnterWriteLock();
            try
            {
                _imapClient = clientToConnect;
                _clientLastCreated = DateTime.UtcNow;
                _logger.LogInformation("Created new IMAP client connection");
            }
            finally
            {
                _lock.ExitWriteLock();
            }

            return _imapClient;
        }
        catch (Exception ex)
        {
            clientToConnect?.Dispose();
            throw new ExchangeException("Failed to create IMAP connection", ex);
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
