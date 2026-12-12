namespace MailFlowMonitor.Tests.Unit.Models;

using MailFlowMonitor.Core.Models;
using Xunit;

public class ApplicationSettingsTests
{
    [Fact]
    public void ApplicationSettings_HasDefaultValues()
    {
        var settings = new ApplicationSettings();

        Assert.NotNull(settings.Smtp);
        Assert.NotNull(settings.Email);
        Assert.NotNull(settings.Exchange);
        Assert.NotNull(settings.Monitoring);
        Assert.Equal("MailFlowMonitor", settings.ApplicationName);
        Assert.Equal("1.0.0", settings.ApplicationVersion);
    }

    [Fact]
    public void SmtpSettings_HasDefaultPort()
    {
        var settings = new SmtpSettings();
        Assert.Equal(587, settings.Port);
    }

    [Fact]
    public void SmtpSettings_HasDefaultTimeout()
    {
        var settings = new SmtpSettings();
        Assert.Equal(30, settings.TimeoutSeconds);
    }

    [Fact]
    public void SmtpSettings_EnableTlsByDefault()
    {
        var settings = new SmtpSettings();
        Assert.True(settings.EnableTls);
    }

    [Fact]
    public void EmailSettings_HasDefaultSubjectPrefix()
    {
        var settings = new EmailSettings();
        Assert.Equal("MailFlowMonitor-Test", settings.SubjectPrefix);
    }

    [Fact]
    public void ExchangeSettings_HasExchange2019AsDefault()
    {
        var settings = new ExchangeSettings();
        Assert.Equal("Exchange2019", settings.ExchangeVersion);
    }

    [Fact]
    public void ExchangeSettings_HasBasicAuthAsDefault()
    {
        var settings = new ExchangeSettings();
        Assert.Equal("Basic", settings.AuthenticationMethod);
    }

    [Fact]
    public void ExchangeSettings_VerifiesCertificateByDefault()
    {
        var settings = new ExchangeSettings();
        Assert.True(settings.VerifyCertificate);
    }

    [Fact]
    public void MonitoringSettings_Has300SecondsDefaultInterval()
    {
        var settings = new MonitoringSettings();
        Assert.Equal(300, settings.IntervalSeconds);
    }

    [Fact]
    public void MonitoringSettings_AutoStartByDefault()
    {
        var settings = new MonitoringSettings();
        Assert.True(settings.AutoStart);
    }

    [Fact]
    public void EmailSendResult_HasPendingStatusByDefault()
    {
        var result = new EmailSendResult();
        Assert.Equal("pending", result.Status);
    }

    [Fact]
    public void EmailReceiveResult_HasPendingStatusByDefault()
    {
        var result = new EmailReceiveResult();
        Assert.Equal("pending", result.Status);
    }

    [Fact]
    public void MonitoringState_HasDefaultMonitoringStatus()
    {
        var state = new MonitoringState();
        Assert.Equal(MonitoringStatus.Stopped, state.Status);
    }

    [Fact]
    public void MonitoringState_HasEmptyErrorListByDefault()
    {
        var state = new MonitoringState();
        Assert.Empty(state.RecentErrors);
    }
}
