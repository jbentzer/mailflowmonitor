using MailFlowMonitor.Api.Authentication;
using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;
using MailFlowMonitor.Services;
using Microsoft.AspNetCore.Authentication;
using Serilog;

var builder = WebApplication.CreateBuilder(args);

Log.Logger = new LoggerConfiguration()
    .MinimumLevel.Information()
    .WriteTo.Console()
    .CreateLogger();

builder.Host.UseSerilog();

var settings = new ApplicationSettings();
builder.Configuration.GetSection("ApplicationSettings").Bind(settings);

var apiKey = builder.Configuration.GetValue<string>("Authentication:ApiKey") ?? "change-me-in-production";

builder.Services.AddSingleton(settings);
builder.Services.AddSingleton<IStateManager, StateManager>();
builder.Services.AddSingleton<IEmailSenderService, EmailSenderService>();
builder.Services.AddSingleton<IExchangeMonitoringService, ExchangeMonitoringService>();
builder.Services.AddSingleton<IMonitoringService, MonitoringBackgroundService>();
builder.Services.AddHostedService(sp => (MonitoringBackgroundService)sp.GetRequiredService<IMonitoringService>());

builder.Services
    .AddAuthentication("ApiKey")
    .AddScheme<ApiKeyAuthenticationSchemeOptions, ApiKeyAuthenticationHandler>("ApiKey", options =>
    {
        options.ApiKey = apiKey;
    });

builder.Services.AddAuthorization();
builder.Services.AddControllers();
builder.Services.AddHealthChecks();

var app = builder.Build();

if (app.Environment.IsDevelopment())
{
    app.UseDeveloperExceptionPage();
}

app.UseRouting();
app.UseAuthentication();
app.UseAuthorization();
app.MapControllers();
app.MapHealthChecks("/api/health");

Log.Information("MailFlowMonitor starting up");
await app.RunAsync();
