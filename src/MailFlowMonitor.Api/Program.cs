using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;
using MailFlowMonitor.Services;
using Serilog;

var builder = WebApplication.CreateBuilder(args);

Log.Logger = new LoggerConfiguration()
    .MinimumLevel.Information()
    .WriteTo.Console()
    .CreateLogger();

builder.Host.UseSerilog();

var settings = new ApplicationSettings();
builder.Configuration.GetSection("ApplicationSettings").Bind(settings);

builder.Services.AddSingleton(settings);
builder.Services.AddSingleton<IStateManager, StateManager>();
builder.Services.AddSingleton<IEmailSenderService, EmailSenderService>();
builder.Services.AddSingleton<IExchangeMonitoringService, ExchangeMonitoringService>();
builder.Services.AddSingleton<IMonitoringService, MonitoringBackgroundService>();
builder.Services.AddHostedService(sp => (MonitoringBackgroundService)sp.GetRequiredService<IMonitoringService>());

builder.Services.AddControllers();
builder.Services.AddHealthChecks();

var app = builder.Build();

if (app.Environment.IsDevelopment())
{
    app.UseDeveloperExceptionPage();
}

app.UseRouting();
app.MapControllers();
app.MapHealthChecks("/api/health");

Log.Information("MailFlowMonitor starting up");
await app.RunAsync();
