namespace MailFlowMonitor.Services;

using MailFlowMonitor.Core.Exceptions;
using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;
using Microsoft.Extensions.Logging;
using System.Net;
using System.Net.Mail;

public class EmailSenderService : IEmailSenderService
{
    private readonly ApplicationSettings _settings;
    private readonly ILogger<EmailSenderService> _logger;

    public EmailSenderService(ApplicationSettings settings, ILogger<EmailSenderService> logger)
    {
        _settings = settings ?? throw new ArgumentNullException(nameof(settings));
        _logger = logger ?? throw new ArgumentNullException(nameof(logger));
    }

    public async Task<EmailSendResult> SendTestEmailAsync(
        string? recipient = null,
        string? customSubject = null,
        CancellationToken cancellationToken = default)
    {
        var messageId = GenerateMessageId();
        var targetRecipient = recipient ?? _settings.Email.Recipient;
        var subject = customSubject ?? $"{_settings.Email.SubjectPrefix}-{messageId}";
        var body = _settings.Email.BodyTemplate.Replace("{timestamp}", DateTime.UtcNow.ToString("O"));

        try
        {
            using (var message = new MailMessage(_settings.Email.Sender, targetRecipient))
            {
                message.Subject = subject;
                message.Body = body;
                message.IsBodyHtml = false;

                using (var client = new SmtpClient(_settings.Smtp.Server, _settings.Smtp.Port))
                {
                    client.EnableSsl = _settings.Smtp.EnableTls;
                    client.Timeout = _settings.Smtp.TimeoutSeconds * 1000;

                    if (!string.IsNullOrEmpty(_settings.Smtp.Username))
                    {
                        client.Credentials = new NetworkCredential(_settings.Smtp.Username, _settings.Smtp.Password);
                    }

                    await client.SendMailAsync(message, cancellationToken);

                    var result = new EmailSendResult
                    {
                        MessageId = messageId,
                        Timestamp = DateTime.UtcNow,
                        Sender = _settings.Email.Sender,
                        Recipient = targetRecipient,
                        Subject = subject,
                        Status = "sent",
                        DeliveryAttempts = 1
                    };

                    _logger.LogInformation($"Email sent successfully: {messageId} to {targetRecipient}");
                    return result;
                }
            }
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, $"Failed to send email: {messageId}");
            return new EmailSendResult
            {
                MessageId = messageId,
                Timestamp = DateTime.UtcNow,
                Sender = _settings.Email.Sender,
                Recipient = targetRecipient,
                Subject = subject,
                Status = "failed",
                Error = ex.Message,
                ExceptionDetails = ex.ToString()
            };
        }
    }

    private string GenerateMessageId()
    {
        var timestamp = DateTime.UtcNow.ToString("yyyyMMdd-HHmmss");
        var random = Guid.NewGuid().ToString().Substring(0, 8);
        return $"msg-{timestamp}-{random}";
    }
}
