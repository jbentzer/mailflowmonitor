namespace MailFlowMonitor.Tests.Unit.Services;

using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;
using MailFlowMonitor.Services;
using Microsoft.Extensions.Logging;
using Moq;
using Xunit;

public class EmailSenderServiceTests
{
    private readonly Mock<ILogger<EmailSenderService>> _loggerMock;
    private readonly ApplicationSettings _settings;
    private readonly EmailSenderService _service;

    public EmailSenderServiceTests()
    {
        _loggerMock = new Mock<ILogger<EmailSenderService>>();
        _settings = new ApplicationSettings
        {
            Email = new EmailSettings
            {
                Sender = "monitor@test.com",
                Recipient = "testbox@test.com",
                SubjectPrefix = "MailFlowMonitor-Test"
            },
            Smtp = new SmtpSettings
            {
                Server = "smtp.test.com",
                Port = 587,
                Username = "test",
                Password = "test",
                EnableTls = true,
                TimeoutSeconds = 30
            }
        };
        _service = new EmailSenderService(_settings, _loggerMock.Object);
    }

    [Fact]
    public async Task SendTestEmailAsync_WithInvalidSmtpServer_ReturnsFailedResult()
    {
        var result = await _service.SendTestEmailAsync();

        Assert.NotNull(result);
        Assert.Equal("failed", result.Status);
        Assert.NotNull(result.Error);
        Assert.False(string.IsNullOrEmpty(result.MessageId));
    }

    [Fact]
    public async Task SendTestEmailAsync_GeneratesUniqueMessageIds()
    {
        var result1 = await _service.SendTestEmailAsync();
        var result2 = await _service.SendTestEmailAsync();

        Assert.NotEqual(result1.MessageId, result2.MessageId);
    }

    [Fact]
    public async Task SendTestEmailAsync_WithCustomRecipient_UsesProvidedRecipient()
    {
        var customRecipient = "custom@test.com";
        var result = await _service.SendTestEmailAsync(recipient: customRecipient);

        Assert.NotNull(result);
        Assert.Equal(customRecipient, result.Recipient);
    }

    [Fact]
    public async Task SendTestEmailAsync_WithoutCustomRecipient_UsesConfiguredRecipient()
    {
        var result = await _service.SendTestEmailAsync();

        Assert.NotNull(result);
        Assert.Equal(_settings.Email.Recipient, result.Recipient);
    }

    [Fact]
    public async Task SendTestEmailAsync_UsesConfiguredSender()
    {
        var result = await _service.SendTestEmailAsync();

        Assert.NotNull(result);
        Assert.Equal(_settings.Email.Sender, result.Sender);
    }

    [Fact]
    public async Task SendTestEmailAsync_PopulatesTimestamp()
    {
        var beforeCall = DateTime.UtcNow;
        var result = await _service.SendTestEmailAsync();
        var afterCall = DateTime.UtcNow;

        Assert.NotNull(result);
        Assert.True(result.Timestamp >= beforeCall);
        Assert.True(result.Timestamp <= afterCall);
    }

    [Fact]
    public async Task SendTestEmailAsync_PopulatesSubject()
    {
        var result = await _service.SendTestEmailAsync();

        Assert.NotNull(result);
        Assert.NotNull(result.Subject);
        Assert.StartsWith(_settings.Email.SubjectPrefix, result.Subject);
    }
}
