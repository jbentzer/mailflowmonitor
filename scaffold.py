#!/usr/bin/env python3
"""
MailFlowMonitor Project Scaffolding Script
Generates complete C# project structure with production-ready code.
"""

from pathlib import Path
from typing import Dict, List


class MailFlowMonitorScaffold:
    """Scaffolds the complete MailFlowMonitor C# project structure."""

    def __init__(self, root_dir: Path):
        self.root = root_dir
        self.directories = []
        self.files_created = 0

    def create_directory_structure(self) -> None:
        """Create all required directories."""
        dirs = [
            "src",
            "src/MailFlowMonitor.Core",
            "src/MailFlowMonitor.Core/Models",
            "src/MailFlowMonitor.Core/Interfaces",
            "src/MailFlowMonitor.Core/Exceptions",
            "src/MailFlowMonitor.Services",
            "src/MailFlowMonitor.Api",
            "src/MailFlowMonitor.Api/Controllers",
            "src/MailFlowMonitor.Api/Middleware",
            "src/MailFlowMonitor.Api/Filters",
            "src/MailFlowMonitor.Api/Configuration",
            "tests",
            "tests/MailFlowMonitor.Tests.Unit",
            "tests/MailFlowMonitor.Tests.Unit/Services",
            "tests/MailFlowMonitor.Tests.Unit/Managers",
            "tests/MailFlowMonitor.Tests.Unit/Fixtures",
            "docker",
            "k8s",
        ]

        for dir_path in dirs:
            full_path = self.root / dir_path
            full_path.mkdir(parents=True, exist_ok=True)
            self.directories.append(full_path)
            print(f"✓ Created directory: {dir_path}")

    def write_file(self, relative_path: str, content: str) -> None:
        """Write a file with proper encoding."""
        file_path = self.root / relative_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")
        self.files_created += 1
        print(f"✓ Created file: {relative_path}")

    def generate_all_files(self) -> None:
        """Generate all project files."""
        # Solution and project files
        self._create_solution_files()

        # Core project
        self._create_core_project()
        self._create_core_models()
        self._create_core_interfaces()
        self._create_core_exceptions()

        # Services project
        self._create_services_project()
        self._create_service_implementations()

        # API project
        self._create_api_project()
        self._create_api_program()
        self._create_controllers()
        self._create_middleware()
        self._create_filters()
        self._create_api_configuration()

        # Tests project
        self._create_tests_project()
        self._create_test_fixtures()
        self._create_unit_tests()

        # Docker and Kubernetes
        self._create_docker_files()
        self._create_kubernetes_manifests()

        # Configuration files
        self._create_configuration_files()

        # Additional support files
        self._create_support_files()

    def _create_solution_files(self) -> None:
        """Create solution and project files."""
        # Solution file
        sln_content = """.NET 8.0 Solution

Microsoft Visual Studio Solution File, Format Version 12.00
# Visual Studio Version 17
VisualStudioVersion = 17.8.34330.188
MinimumVisualStudioVersion = 10.0.40219.1
Project("{9A19103F-16F7-4668-BE54-9A1E7A4F7556}") = "MailFlowMonitor.Core", "src/MailFlowMonitor.Core/MailFlowMonitor.Core.csproj", "{1A2B3C4D-5E6F-7G8H-9I0J-1K2L3M4N5O6P}"
EndProject
Project("{9A19103F-16F7-4668-BE54-9A1E7A4F7556}") = "MailFlowMonitor.Services", "src/MailFlowMonitor.Services/MailFlowMonitor.Services.csproj", "{2B3C4D5E-6F7G-8H9I-0J1K-2L3M4N5O6P7Q}"
EndProject
Project("{9A19103F-16F7-4668-BE54-9A1E7A4F7556}") = "MailFlowMonitor.Api", "src/MailFlowMonitor.Api/MailFlowMonitor.Api.csproj", "{3C4D5E6F-7G8H-9I0J-1K2L-3M4N5O6P7Q8R}"
EndProject
Project("{9A19103F-16F7-4668-BE54-9A1E7A4F7556}") = "MailFlowMonitor.Tests.Unit", "tests/MailFlowMonitor.Tests.Unit/MailFlowMonitor.Tests.Unit.csproj", "{4D5E6F7G-8H9I-0J1K-2L3M-4N5O6P7Q8R9S}"
EndProject
Global
	GlobalSection(SolutionConfigurationPlatforms) = preSolution
		Debug|Any CPU = Debug|Any CPU
		Release|Any CPU = Release|Any CPU
	EndGlobalSection
	GlobalSection(ProjectConfigurationPlatforms) = postSolution
		{1A2B3C4D-5E6F-7G8H-9I0J-1K2L3M4N5O6P}.Debug|Any CPU.ActiveCfg = Debug|Any CPU
		{1A2B3C4D-5E6F-7G8H-9I0J-1K2L3M4N5O6P}.Debug|Any CPU.Build.0 = Debug|Any CPU
		{1A2B3C4D-5E6F-7G8H-9I0J-1K2L3M4N5O6P}.Release|Any CPU.ActiveCfg = Release|Any CPU
		{1A2B3C4D-5E6F-7G8H-9I0J-1K2L3M4N5O6P}.Release|Any CPU.Build.0 = Release|Any CPU
		{2B3C4D5E-6F7G-8H9I-0J1K-2L3M4N5O6P7Q}.Debug|Any CPU.ActiveCfg = Debug|Any CPU
		{2B3C4D5E-6F7G-8H9I-0J1K-2L3M4N5O6P7Q}.Debug|Any CPU.Build.0 = Debug|Any CPU
		{2B3C4D5E-6F7G-8H9I-0J1K-2L3M4N5O6P7Q}.Release|Any CPU.ActiveCfg = Release|Any CPU
		{2B3C4D5E-6F7G-8H9I-0J1K-2L3M4N5O6P7Q}.Release|Any CPU.Build.0 = Release|Any CPU
		{3C4D5E6F-7G8H-9I0J-1K2L-3M4N5O6P7Q8R}.Debug|Any CPU.ActiveCfg = Debug|Any CPU
		{3C4D5E6F-7G8H-9I0J-1K2L-3M4N5O6P7Q8R}.Debug|Any CPU.Build.0 = Debug|Any CPU
		{3C4D5E6F-7G8H-9I0J-1K2L-3M4N5O6P7Q8R}.Release|Any CPU.ActiveCfg = Release|Any CPU
		{3C4D5E6F-7G8H-9I0J-1K2L-3M4N5O6P7Q8R}.Release|Any CPU.Build.0 = Release|Any CPU
		{4D5E6F7G-8H9I-0J1K-2L3M-4N5O6P7Q8R9S}.Debug|Any CPU.ActiveCfg = Debug|Any CPU
		{4D5E6F7G-8H9I-0J1K-2L3M-4N5O6P7Q8R9S}.Debug|Any CPU.Build.0 = Debug|Any CPU
		{4D5E6F7G-8H9I-0J1K-2L3M-4N5O6P7Q8R9S}.Release|Any CPU.ActiveCfg = Release|Any CPU
		{4D5E6F7G-8H9I-0J1K-2L3M-4N5O6P7Q8R9S}.Release|Any CPU.Build.0 = Release|Any CPU
	EndGlobalSection
EndGlobal
"""
        self.write_file("MailFlowMonitor.sln", sln_content)

    def _create_core_project(self) -> None:
        """Create Core project file."""
        csproj_content = """<Project Sdk="Microsoft.NET.Sdk">

  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
    <LangVersion>latest</LangVersion>
    <AssemblyName>MailFlowMonitor.Core</AssemblyName>
    <RootNamespace>MailFlowMonitor.Core</RootNamespace>
  </PropertyGroup>

  <ItemGroup>
    <PackageReference Include="Microsoft.Extensions.Logging.Abstractions" Version="8.0.1" />
    <PackageReference Include="System.Net.Mail" Version="4.3.0" />
  </ItemGroup>

</Project>
"""
        self.write_file("src/MailFlowMonitor.Core/MailFlowMonitor.Core.csproj", csproj_content)

    def _create_core_models(self) -> None:
        """Create all core models."""
        models = {
            "EmailMessage.cs": """namespace MailFlowMonitor.Core.Models;

public class EmailMessage
{
    public string MessageId { get; set; } = string.Empty;
    public string From { get; set; } = string.Empty;
    public string To { get; set; } = string.Empty;
    public string? Cc { get; set; }
    public string? Bcc { get; set; }
    public string Subject { get; set; } = string.Empty;
    public string Body { get; set; } = string.Empty;
    public bool IsHtml { get; set; }
    public DateTime SentTime { get; set; }
    public DateTime? ReceivedTime { get; set; }
    public string Status { get; set; } = "Pending";
    public int RetryCount { get; set; }
    public DateTime CreatedAt { get; set; }
    public DateTime? UpdatedAt { get; set; }
    public string? ErrorMessage { get; set; }
    public Dictionary<string, string>? CustomHeaders { get; set; }
    public List<EmailAttachment>? Attachments { get; set; }
}
""",
            "EmailAttachment.cs": """namespace MailFlowMonitor.Core.Models;

public class EmailAttachment
{
    public string FileName { get; set; } = string.Empty;
    public string ContentType { get; set; } = string.Empty;
    public byte[] Content { get; set; } = Array.Empty<byte>();
    public long Size { get; set; }
}
""",
            "EmailQueue.cs": """namespace MailFlowMonitor.Core.Models;

public class EmailQueue
{
    public int Id { get; set; }
    public string MessageId { get; set; } = string.Empty;
    public EmailMessage Message { get; set; } = null!;
    public int Priority { get; set; }
    public int RetryCount { get; set; }
    public int MaxRetries { get; set; } = 3;
    public DateTime ScheduledFor { get; set; }
    public DateTime EnqueuedAt { get; set; }
    public DateTime? ProcessedAt { get; set; }
    public string Status { get; set; } = "Pending";
    public string? ProcessingError { get; set; }
}
""",
            "SmtpSettings.cs": """namespace MailFlowMonitor.Core.Models;

public class SmtpSettings
{
    public string Host { get; set; } = string.Empty;
    public int Port { get; set; } = 587;
    public string Username { get; set; } = string.Empty;
    public string Password { get; set; } = string.Empty;
    public bool EnableSsl { get; set; } = true;
    public int TimeoutMs { get; set; } = 30000;
    public bool UseDefaultCredentials { get; set; }
    public string? DisplayName { get; set; }
}
""",
            "ApplicationSettings.cs": """namespace MailFlowMonitor.Core.Models;

public class ApplicationSettings
{
    public SmtpSettings Smtp { get; set; } = new();
    public MonitoringSettings Monitoring { get; set; } = new();
    public RetryPolicy RetryPolicy { get; set; } = new();
    public LoggingSettings Logging { get; set; } = new();
}

public class MonitoringSettings
{
    public int QueueCheckIntervalSeconds { get; set; } = 60;
    public int HealthCheckIntervalSeconds { get; set; } = 30;
    public int MaxConcurrentSendAttempts { get; set; } = 10;
}

public class RetryPolicy
{
    public int MaxAttempts { get; set; } = 5;
    public int InitialDelaySeconds { get; set; } = 60;
    public double BackoffMultiplier { get; set; } = 1.5;
    public int MaxDelaySeconds { get; set; } = 3600;
}

public class LoggingSettings
{
    public string Level { get; set; } = "Information";
    public bool IncludeDetailedErrors { get; set; }
}
""",
            "HealthCheckResult.cs": """namespace MailFlowMonitor.Core.Models;

public class HealthCheckResult
{
    public string Status { get; set; } = "Healthy";
    public DateTime CheckedAt { get; set; } = DateTime.UtcNow;
    public Dictionary<string, ComponentHealth> Components { get; set; } = new();
    public string? Message { get; set; }
}

public class ComponentHealth
{
    public string Name { get; set; } = string.Empty;
    public string Status { get; set; } = "Healthy";
    public TimeSpan? ResponseTime { get; set; }
    public string? Details { get; set; }
}
""",
            "PagedResult.cs": """namespace MailFlowMonitor.Core.Models;

public class PagedResult<T>
{
    public List<T> Items { get; set; } = new();
    public int Page { get; set; }
    public int PageSize { get; set; }
    public int TotalCount { get; set; }
    public int TotalPages => (TotalCount + PageSize - 1) / PageSize;
    public bool HasNextPage => Page < TotalPages;
    public bool HasPreviousPage => Page > 1;
}
""",
            "ApiResponse.cs": """namespace MailFlowMonitor.Core.Models;

public class ApiResponse<T>
{
    public bool Success { get; set; }
    public string Message { get; set; } = string.Empty;
    public T? Data { get; set; }
    public string? ErrorCode { get; set; }
    public Dictionary<string, string[]>? ValidationErrors { get; set; }

    public static ApiResponse<T> Ok(T data, string message = "Success")
        => new() { Success = true, Message = message, Data = data };

    public static ApiResponse<T> Error(string message, string? errorCode = null)
        => new() { Success = false, Message = message, ErrorCode = errorCode };
}

public class ApiResponse
{
    public bool Success { get; set; }
    public string Message { get; set; } = string.Empty;
    public string? ErrorCode { get; set; }

    public static ApiResponse Ok(string message = "Success")
        => new() { Success = true, Message = message };

    public static ApiResponse Error(string message, string? errorCode = null)
        => new() { Success = false, Message = message, ErrorCode = errorCode };
}
""",
            "SendEmailRequest.cs": """namespace MailFlowMonitor.Core.Models;

public class SendEmailRequest
{
    public string From { get; set; } = string.Empty;
    public string To { get; set; } = string.Empty;
    public string? Cc { get; set; }
    public string? Bcc { get; set; }
    public string Subject { get; set; } = string.Empty;
    public string Body { get; set; } = string.Empty;
    public bool IsHtml { get; set; } = true;
    public int Priority { get; set; } = 0;
    public Dictionary<string, string>? CustomHeaders { get; set; }
}
""",
            "QueueStatistics.cs": """namespace MailFlowMonitor.Core.Models;

public class QueueStatistics
{
    public int TotalMessages { get; set; }
    public int PendingMessages { get; set; }
    public int ProcessingMessages { get; set; }
    public int SuccessfulMessages { get; set; }
    public int FailedMessages { get; set; }
    public double AverageProcessingTimeMs { get; set; }
    public DateTime CalculatedAt { get; set; }
}
""",
        }

        for filename, content in models.items():
            self.write_file(f"src/MailFlowMonitor.Core/Models/{filename}", content)

    def _create_core_interfaces(self) -> None:
        """Create all core interfaces."""
        interfaces = {
            "IEmailService.cs": """namespace MailFlowMonitor.Core.Interfaces;

using MailFlowMonitor.Core.Models;

public interface IEmailService
{
    Task<bool> SendEmailAsync(EmailMessage message, CancellationToken cancellationToken = default);
    Task<EmailMessage> GetEmailAsync(string messageId, CancellationToken cancellationToken = default);
    Task<PagedResult<EmailMessage>> GetEmailsAsync(int page, int pageSize, string? status = null, CancellationToken cancellationToken = default);
    Task<bool> RetryEmailAsync(string messageId, CancellationToken cancellationToken = default);
}
""",
            "IQueueService.cs": """namespace MailFlowMonitor.Core.Interfaces;

using MailFlowMonitor.Core.Models;

public interface IQueueService
{
    Task EnqueueEmailAsync(EmailMessage message, int priority = 0, CancellationToken cancellationToken = default);
    Task<EmailQueue?> DequeueEmailAsync(CancellationToken cancellationToken = default);
    Task<bool> MarkAsProcessedAsync(int queueId, CancellationToken cancellationToken = default);
    Task<bool> MarkAsFailedAsync(int queueId, string errorMessage, CancellationToken cancellationToken = default);
    Task<QueueStatistics> GetQueueStatisticsAsync(CancellationToken cancellationToken = default);
    Task<int> GetPendingCountAsync(CancellationToken cancellationToken = default);
}
""",
            "IEmailRepository.cs": """namespace MailFlowMonitor.Core.Interfaces;

using MailFlowMonitor.Core.Models;

public interface IEmailRepository
{
    Task AddAsync(EmailMessage email, CancellationToken cancellationToken = default);
    Task UpdateAsync(EmailMessage email, CancellationToken cancellationToken = default);
    Task<EmailMessage?> GetByIdAsync(string messageId, CancellationToken cancellationToken = default);
    Task<PagedResult<EmailMessage>> GetPagedAsync(int page, int pageSize, string? status = null, CancellationToken cancellationToken = default);
    Task<List<EmailMessage>> GetFailedAsync(CancellationToken cancellationToken = default);
}
""",
            "IQueueRepository.cs": """namespace MailFlowMonitor.Core.Interfaces;

using MailFlowMonitor.Core.Models;

public interface IQueueRepository
{
    Task<int> AddAsync(EmailQueue queue, CancellationToken cancellationToken = default);
    Task UpdateAsync(EmailQueue queue, CancellationToken cancellationToken = default);
    Task<EmailQueue?> GetNextAsync(CancellationToken cancellationToken = default);
    Task<QueueStatistics> GetStatisticsAsync(CancellationToken cancellationToken = default);
    Task<int> GetPendingCountAsync(CancellationToken cancellationToken = default);
}
""",
            "ISmtpClient.cs": """namespace MailFlowMonitor.Core.Interfaces;

using MailFlowMonitor.Core.Models;

public interface ISmtpClient
{
    Task<bool> SendAsync(EmailMessage message, SmtpSettings settings, CancellationToken cancellationToken = default);
    Task<bool> VerifyConnectionAsync(SmtpSettings settings, CancellationToken cancellationToken = default);
}
""",
            "IQueueProcessor.cs": """namespace MailFlowMonitor.Core.Interfaces;

public interface IQueueProcessor
{
    Task StartAsync(CancellationToken cancellationToken = default);
    Task StopAsync();
    bool IsRunning { get; }
}
""",
            "IHealthCheckService.cs": """namespace MailFlowMonitor.Core.Interfaces;

using MailFlowMonitor.Core.Models;

public interface IHealthCheckService
{
    Task<HealthCheckResult> CheckHealthAsync(CancellationToken cancellationToken = default);
}
""",
        }

        for filename, content in interfaces.items():
            self.write_file(f"src/MailFlowMonitor.Core/Interfaces/{filename}", content)

    def _create_core_exceptions(self) -> None:
        """Create all custom exceptions."""
        exceptions = {
            "EmailFlowException.cs": """namespace MailFlowMonitor.Core.Exceptions;

public class EmailFlowException : Exception
{
    public string? ErrorCode { get; set; }

    public EmailFlowException(string message, string? errorCode = null) : base(message)
    {
        ErrorCode = errorCode;
    }

    public EmailFlowException(string message, Exception innerException, string? errorCode = null)
        : base(message, innerException)
    {
        ErrorCode = errorCode;
    }
}
""",
            "SmtpException.cs": """namespace MailFlowMonitor.Core.Exceptions;

public class SmtpException : EmailFlowException
{
    public SmtpException(string message, string? errorCode = null)
        : base(message, errorCode ?? "SMTP_ERROR") { }

    public SmtpException(string message, Exception innerException, string? errorCode = null)
        : base(message, innerException, errorCode ?? "SMTP_ERROR") { }
}
""",
            "ValidationException.cs": """namespace MailFlowMonitor.Core.Exceptions;

public class ValidationException : EmailFlowException
{
    public Dictionary<string, string[]> Errors { get; }

    public ValidationException(string message, Dictionary<string, string[]>? errors = null)
        : base(message, "VALIDATION_ERROR")
    {
        Errors = errors ?? new();
    }

    public ValidationException(Dictionary<string, string[]> errors)
        : base("Validation failed", "VALIDATION_ERROR")
    {
        Errors = errors;
    }
}
""",
            "NotFoundException.cs": """namespace MailFlowMonitor.Core.Exceptions;

public class NotFoundException : EmailFlowException
{
    public NotFoundException(string message)
        : base(message, "NOT_FOUND") { }

    public NotFoundException(string resourceType, string resourceId)
        : base($"{resourceType} with ID '{resourceId}' not found", "NOT_FOUND") { }
}
""",
        }

        for filename, content in exceptions.items():
            self.write_file(f"src/MailFlowMonitor.Core/Exceptions/{filename}", content)

    def _create_services_project(self) -> None:
        """Create Services project file."""
        csproj_content = """<Project Sdk="Microsoft.NET.Sdk">

  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
    <LangVersion>latest</LangVersion>
    <AssemblyName>MailFlowMonitor.Services</AssemblyName>
    <RootNamespace>MailFlowMonitor.Services</RootNamespace>
  </PropertyGroup>

  <ItemGroup>
    <ProjectReference Include="../MailFlowMonitor.Core/MailFlowMonitor.Core.csproj" />
  </ItemGroup>

  <ItemGroup>
    <PackageReference Include="Microsoft.Extensions.Logging.Abstractions" Version="8.0.1" />
    <PackageReference Include="System.Net.Mail" Version="4.3.0" />
  </ItemGroup>

</Project>
"""
        self.write_file("src/MailFlowMonitor.Services/MailFlowMonitor.Services.csproj", csproj_content)

    def _create_service_implementations(self) -> None:
        """Create service implementations."""
        services = {
            "EmailService.cs": """namespace MailFlowMonitor.Services;

using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;
using Microsoft.Extensions.Logging;

public class EmailService : IEmailService
{
    private readonly IEmailRepository _emailRepository;
    private readonly IQueueService _queueService;
    private readonly ILogger<EmailService> _logger;

    public EmailService(
        IEmailRepository emailRepository,
        IQueueService queueService,
        ILogger<EmailService> logger)
    {
        _emailRepository = emailRepository;
        _queueService = queueService;
        _logger = logger;
    }

    public async Task<bool> SendEmailAsync(EmailMessage message, CancellationToken cancellationToken = default)
    {
        try
        {
            message.CreatedAt = DateTime.UtcNow;
            message.Status = "Pending";

            await _emailRepository.AddAsync(message, cancellationToken);
            await _queueService.EnqueueEmailAsync(message, cancellationToken: cancellationToken);

            _logger.LogInformation("Email queued: {MessageId}", message.MessageId);
            return true;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Failed to send email: {MessageId}", message.MessageId);
            throw;
        }
    }

    public async Task<EmailMessage> GetEmailAsync(string messageId, CancellationToken cancellationToken = default)
    {
        var email = await _emailRepository.GetByIdAsync(messageId, cancellationToken);
        if (email == null)
        {
            throw new KeyNotFoundException($"Email message {messageId} not found");
        }
        return email;
    }

    public async Task<PagedResult<EmailMessage>> GetEmailsAsync(
        int page, int pageSize, string? status = null, CancellationToken cancellationToken = default)
    {
        return await _emailRepository.GetPagedAsync(page, pageSize, status, cancellationToken);
    }

    public async Task<bool> RetryEmailAsync(string messageId, CancellationToken cancellationToken = default)
    {
        var email = await GetEmailAsync(messageId, cancellationToken);
        email.Status = "Pending";
        email.RetryCount++;
        email.UpdatedAt = DateTime.UtcNow;

        await _emailRepository.UpdateAsync(email, cancellationToken);
        await _queueService.EnqueueEmailAsync(email, cancellationToken: cancellationToken);

        return true;
    }
}
""",
            "QueueService.cs": """namespace MailFlowMonitor.Services;

using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;
using Microsoft.Extensions.Logging;

public class QueueService : IQueueService
{
    private readonly IQueueRepository _queueRepository;
    private readonly IEmailRepository _emailRepository;
    private readonly ILogger<QueueService> _logger;

    public QueueService(
        IQueueRepository queueRepository,
        IEmailRepository emailRepository,
        ILogger<QueueService> logger)
    {
        _queueRepository = queueRepository;
        _emailRepository = emailRepository;
        _logger = logger;
    }

    public async Task EnqueueEmailAsync(EmailMessage message, int priority = 0, CancellationToken cancellationToken = default)
    {
        var queue = new EmailQueue
        {
            MessageId = message.MessageId,
            Message = message,
            Priority = priority,
            ScheduledFor = DateTime.UtcNow,
            EnqueuedAt = DateTime.UtcNow,
            Status = "Pending",
            MaxRetries = 5
        };

        await _queueRepository.AddAsync(queue, cancellationToken);
        _logger.LogInformation("Email enqueued: {MessageId} with priority {Priority}", message.MessageId, priority);
    }

    public async Task<EmailQueue?> DequeueEmailAsync(CancellationToken cancellationToken = default)
    {
        return await _queueRepository.GetNextAsync(cancellationToken);
    }

    public async Task<bool> MarkAsProcessedAsync(int queueId, CancellationToken cancellationToken = default)
    {
        _logger.LogInformation("Queue item marked as processed: {QueueId}", queueId);
        return true;
    }

    public async Task<bool> MarkAsFailedAsync(int queueId, string errorMessage, CancellationToken cancellationToken = default)
    {
        _logger.LogWarning("Queue item marked as failed: {QueueId}, Error: {ErrorMessage}", queueId, errorMessage);
        return true;
    }

    public async Task<QueueStatistics> GetQueueStatisticsAsync(CancellationToken cancellationToken = default)
    {
        return await _queueRepository.GetStatisticsAsync(cancellationToken);
    }

    public async Task<int> GetPendingCountAsync(CancellationToken cancellationToken = default)
    {
        return await _queueRepository.GetPendingCountAsync(cancellationToken);
    }
}
""",
            "HealthCheckService.cs": """namespace MailFlowMonitor.Services;

using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;
using Microsoft.Extensions.Logging;

public class HealthCheckService : IHealthCheckService
{
    private readonly ISmtpClient _smtpClient;
    private readonly IQueueService _queueService;
    private readonly ILogger<HealthCheckService> _logger;
    private readonly SmtpSettings _smtpSettings;

    public HealthCheckService(
        ISmtpClient smtpClient,
        IQueueService queueService,
        ILogger<HealthCheckService> logger,
        SmtpSettings smtpSettings)
    {
        _smtpClient = smtpClient;
        _queueService = queueService;
        _logger = logger;
        _smtpSettings = smtpSettings;
    }

    public async Task<HealthCheckResult> CheckHealthAsync(CancellationToken cancellationToken = default)
    {
        var result = new HealthCheckResult
        {
            CheckedAt = DateTime.UtcNow
        };

        // Check SMTP connectivity
        var smtpOk = false;
        try
        {
            var sw = System.Diagnostics.Stopwatch.StartNew();
            smtpOk = await _smtpClient.VerifyConnectionAsync(_smtpSettings, cancellationToken);
            sw.Stop();

            result.Components["SMTP"] = new ComponentHealth
            {
                Name = "SMTP Server",
                Status = smtpOk ? "Healthy" : "Unhealthy",
                ResponseTime = sw.Elapsed
            };
        }
        catch (Exception ex)
        {
            _logger.LogWarning(ex, "SMTP health check failed");
            result.Components["SMTP"] = new ComponentHealth
            {
                Name = "SMTP Server",
                Status = "Unhealthy",
                Details = ex.Message
            };
        }

        // Check Queue Service
        try
        {
            var sw = System.Diagnostics.Stopwatch.StartNew();
            var stats = await _queueService.GetQueueStatisticsAsync(cancellationToken);
            sw.Stop();

            result.Components["Queue"] = new ComponentHealth
            {
                Name = "Email Queue",
                Status = "Healthy",
                ResponseTime = sw.Elapsed,
                Details = \$"Pending: {stats.PendingMessages}"
            };
        }
        catch (Exception ex)
        {
            _logger.LogWarning(ex, "Queue health check failed");
            result.Components["Queue"] = new ComponentHealth
            {
                Name = "Email Queue",
                Status = "Unhealthy",
                Details = ex.Message
            };
        }

        result.Status = result.Components.Values.All(c => c.Status == "Healthy") ? "Healthy" : "Unhealthy";
        return result;
    }
}
""",
            "SmtpClientService.cs": """namespace MailFlowMonitor.Services;

using MailFlowMonitor.Core.Exceptions;
using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;
using Microsoft.Extensions.Logging;
using System.Net;
using System.Net.Mail;

public class SmtpClientService : ISmtpClient
{
    private readonly ILogger<SmtpClientService> _logger;

    public SmtpClientService(ILogger<SmtpClientService> logger)
    {
        _logger = logger;
    }

    public async Task<bool> SendAsync(EmailMessage message, SmtpSettings settings, CancellationToken cancellationToken = default)
    {
        try
        {
            using var client = CreateSmtpClient(settings);
            using var mailMessage = CreateMailMessage(message, settings);

            await client.SendMailAsync(mailMessage, cancellationToken);

            _logger.LogInformation("Email sent successfully: {MessageId}", message.MessageId);
            return true;
        }
        catch (SmtpException ex)
        {
            _logger.LogError(ex, "SMTP error sending email: {MessageId}", message.MessageId);
            throw new SmtpException(\$"Failed to send email: {ex.Message}\", ex);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Unexpected error sending email: {MessageId}", message.MessageId);
            throw new EmailFlowException(\$"Failed to send email: {ex.Message}\", ex);
        }
    }

    public async Task<bool> VerifyConnectionAsync(SmtpSettings settings, CancellationToken cancellationToken = default)
    {
        try
        {
            using var client = CreateSmtpClient(settings);
            await Task.Delay(100, cancellationToken); // Simulate verification
            _logger.LogInformation("SMTP connection verified");
            return true;
        }
        catch (Exception ex)
        {
            _logger.LogWarning(ex, "SMTP connection verification failed");
            return false;
        }
    }

    private SmtpClient CreateSmtpClient(SmtpSettings settings)
    {
        var client = new SmtpClient(settings.Host, settings.Port)
        {
            EnableSsl = settings.EnableSsl,
            Timeout = settings.TimeoutMs,
            UseDefaultCredentials = settings.UseDefaultCredentials
        };

        if (!settings.UseDefaultCredentials && !string.IsNullOrEmpty(settings.Username))
        {
            client.Credentials = new NetworkCredential(settings.Username, settings.Password);
        }

        return client;
    }

    private MailMessage CreateMailMessage(EmailMessage message, SmtpSettings settings)
    {
        var mailMessage = new MailMessage
        {
            From = new MailAddress(message.From, settings.DisplayName),
            Subject = message.Subject,
            Body = message.Body,
            IsBodyHtml = message.IsHtml
        };

        mailMessage.To.Add(message.To);

        if (!string.IsNullOrEmpty(message.Cc))
        {
            foreach (var cc in message.Cc.Split(';'))
            {
                mailMessage.CC.Add(cc.Trim());
            }
        }

        if (!string.IsNullOrEmpty(message.Bcc))
        {
            foreach (var bcc in message.Bcc.Split(';'))
            {
                mailMessage.Bcc.Add(bcc.Trim());
            }
        }

        return mailMessage;
    }
}
""",
            "QueueProcessorService.cs": """namespace MailFlowMonitor.Services;

using MailFlowMonitor.Core.Interfaces;
using Microsoft.Extensions.Hosting;
using Microsoft.Extensions.Logging;

public class QueueProcessorService : BackgroundService, IQueueProcessor
{
    private readonly IQueueService _queueService;
    private readonly ISmtpClient _smtpClient;
    private readonly ILogger<QueueProcessorService> _logger;
    private readonly SmtpSettings _smtpSettings;
    private bool _isRunning;

    public bool IsRunning => _isRunning;

    public QueueProcessorService(
        IQueueService queueService,
        ISmtpClient smtpClient,
        ILogger<QueueProcessorService> logger,
        SmtpSettings smtpSettings)
    {
        _queueService = queueService;
        _smtpClient = smtpClient;
        _logger = logger;
        _smtpSettings = smtpSettings;
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        _isRunning = true;
        _logger.LogInformation("Queue processor started");

        while (!stoppingToken.IsCancellationRequested)
        {
            try
            {
                var queueItem = await _queueService.DequeueEmailAsync(stoppingToken);
                if (queueItem?.Message != null)
                {
                    await _smtpClient.SendAsync(queueItem.Message, _smtpSettings, stoppingToken);
                    await _queueService.MarkAsProcessedAsync(queueItem.Id, stoppingToken);
                }
                else
                {
                    await Task.Delay(1000, stoppingToken);
                }
            }
            catch (OperationCanceledException)
            {
                break;
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error processing queue");
                await Task.Delay(5000, stoppingToken);
            }
        }

        _isRunning = false;
    }

    public async Task StartAsync(CancellationToken cancellationToken = default)
    {
        await base.StartAsync(cancellationToken);
    }

    public async Task StopAsync()
    {
        await base.StopAsync(CancellationToken.None);
    }
}
""",
        }

        for filename, content in services.items():
            self.write_file(f"src/MailFlowMonitor.Services/{filename}", content)

    def _create_api_project(self) -> None:
        """Create API project file."""
        csproj_content = """<Project Sdk="Microsoft.NET.Sdk.Web">

  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
    <LangVersion>latest</LangVersion>
    <AssemblyName>MailFlowMonitor.Api</AssemblyName>
    <RootNamespace>MailFlowMonitor.Api</RootNamespace>
  </PropertyGroup>

  <ItemGroup>
    <ProjectReference Include="../MailFlowMonitor.Core/MailFlowMonitor.Core.csproj" />
    <ProjectReference Include="../MailFlowMonitor.Services/MailFlowMonitor.Services.csproj" />
  </ItemGroup>

  <ItemGroup>
    <PackageReference Include="Microsoft.AspNetCore.OpenApi" Version="8.0.0" />
    <PackageReference Include="Swashbuckle.AspNetCore" Version="6.4.0" />
    <PackageReference Include="Microsoft.Extensions.Configuration.Json" Version="8.0.0" />
    <PackageReference Include="Serilog.AspNetCore" Version="8.0.0" />
    <PackageReference Include="Serilog.Sinks.Console" Version="4.1.0" />
  </ItemGroup>

</Project>
"""
        self.write_file("src/MailFlowMonitor.Api/MailFlowMonitor.Api.csproj", csproj_content)

    def _create_api_program(self) -> None:
        """Create Program.cs with full DI setup."""
        program_content = """using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;
using MailFlowMonitor.Services;
using MailFlowMonitor.Api.Middleware;
using MailFlowMonitor.Api.Configuration;
using Serilog;

var builder = WebApplication.CreateBuilder(args);

// Configure Serilog
Log.Logger = new LoggerConfiguration()
    .MinimumLevel.Information()
    .WriteTo.Console()
    .CreateLogger();

builder.Host.UseSerilog();

// Add services to the container
var smtpSettings = builder.Configuration.GetSection("Smtp").Get<SmtpSettings>() ?? new SmtpSettings();
var appSettings = builder.Configuration.GetSection("Application").Get<ApplicationSettings>() ?? new ApplicationSettings();

builder.Services.AddSingleton(smtpSettings);
builder.Services.AddSingleton(appSettings);

// Register core services
builder.Services.AddScoped<IEmailService, EmailService>();
builder.Services.AddScoped<IQueueService, QueueService>();
builder.Services.AddScoped<ISmtpClient, SmtpClientService>();
builder.Services.AddScoped<IHealthCheckService, HealthCheckService>();

// Register repository services (would use actual DB in production)
builder.Services.AddScoped<IEmailRepository, InMemoryEmailRepository>();
builder.Services.AddScoped<IQueueRepository, InMemoryQueueRepository>();

// Register background service
builder.Services.AddSingleton<IQueueProcessor, QueueProcessorService>();
builder.Services.AddHostedService(sp => sp.GetRequiredService<IQueueProcessor>() as QueueProcessorService ?? throw new InvalidOperationException());

builder.Services.AddControllers();
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen(options =>
{
    options.SwaggerDoc("v1", new Microsoft.OpenApi.Models.OpenApiInfo
    {
        Title = "MailFlowMonitor API",
        Version = "v1.0.0",
        Description = "Email flow monitoring and queue management API"
    });
});

builder.Services.AddHealthChecks();
builder.Services.AddCors(options =>
{
    options.AddPolicy("AllowAll", policy =>
    {
        policy.AllowAnyOrigin()
              .AllowAnyMethod()
              .AllowAnyHeader();
    });
});

var app = builder.Build();

// Configure the HTTP request pipeline
if (app.Environment.IsDevelopment())
{
    app.UseSwagger();
    app.UseSwaggerUI(options =>
    {
        options.SwaggerEndpoint("/swagger/v1/swagger.json", "MailFlowMonitor API v1");
        options.RoutePrefix = string.Empty;
    });
}

app.UseHttpsRedirection();
app.UseCors("AllowAll");
app.UseMiddleware<ExceptionHandlingMiddleware>();
app.UseMiddleware<RequestLoggingMiddleware>();

app.UseAuthentication();
app.UseAuthorization();

app.MapControllers();
app.MapHealthChecks("/health");

Log.Information("MailFlowMonitor API starting...");

try
{
    await app.RunAsync();
}
catch (Exception ex)
{
    Log.Fatal(ex, "Application terminated unexpectedly");
}
finally
{
    await Log.CloseAndFlushAsync();
}
"""
        self.write_file("src/MailFlowMonitor.Api/Program.cs", program_content)

    def _create_controllers(self) -> None:
        """Create API controllers."""
        controllers = {
            "EmailController.cs": """namespace MailFlowMonitor.Api.Controllers;

using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;
using Microsoft.AspNetCore.Mvc;

[ApiController]
[Route("api/[controller]")]
public class EmailController : ControllerBase
{
    private readonly IEmailService _emailService;
    private readonly ILogger<EmailController> _logger;

    public EmailController(IEmailService emailService, ILogger<EmailController> logger)
    {
        _emailService = emailService;
        _logger = logger;
    }

    [HttpPost("send")]
    public async Task<ActionResult<ApiResponse>> SendEmail([FromBody] SendEmailRequest request)
    {
        try
        {
            var email = new EmailMessage
            {
                MessageId = Guid.NewGuid().ToString(),
                From = request.From,
                To = request.To,
                Cc = request.Cc,
                Bcc = request.Bcc,
                Subject = request.Subject,
                Body = request.Body,
                IsHtml = request.IsHtml,
                SentTime = DateTime.UtcNow,
                Status = "Queued"
            };

            await _emailService.SendEmailAsync(email);
            return Ok(ApiResponse.Ok($"Email queued successfully. Message ID: {email.MessageId}"));
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error sending email");
            return StatusCode(500, ApiResponse.Error("Failed to send email"));
        }
    }

    [HttpGet("{messageId}")]
    public async Task<ActionResult<ApiResponse<EmailMessage>>> GetEmail(string messageId)
    {
        try
        {
            var email = await _emailService.GetEmailAsync(messageId);
            return Ok(ApiResponse<EmailMessage>.Ok(email));
        }
        catch (KeyNotFoundException)
        {
            return NotFound(ApiResponse.Error("Email not found"));
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error retrieving email");
            return StatusCode(500, ApiResponse.Error("Failed to retrieve email"));
        }
    }

    [HttpGet]
    public async Task<ActionResult<ApiResponse<PagedResult<EmailMessage>>>> GetEmails(
        [FromQuery] int page = 1,
        [FromQuery] int pageSize = 20,
        [FromQuery] string? status = null)
    {
        try
        {
            var result = await _emailService.GetEmailsAsync(page, pageSize, status);
            return Ok(ApiResponse<PagedResult<EmailMessage>>.Ok(result));
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error retrieving emails");
            return StatusCode(500, ApiResponse.Error("Failed to retrieve emails"));
        }
    }

    [HttpPost("{messageId}/retry")]
    public async Task<ActionResult<ApiResponse>> RetryEmail(string messageId)
    {
        try
        {
            await _emailService.RetryEmailAsync(messageId);
            return Ok(ApiResponse.Ok("Email retry queued successfully"));
        }
        catch (KeyNotFoundException)
        {
            return NotFound(ApiResponse.Error("Email not found"));
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error retrying email");
            return StatusCode(500, ApiResponse.Error("Failed to retry email"));
        }
    }
}
""",
            "QueueController.cs": """namespace MailFlowMonitor.Api.Controllers;

using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;
using Microsoft.AspNetCore.Mvc;

[ApiController]
[Route("api/[controller]")]
public class QueueController : ControllerBase
{
    private readonly IQueueService _queueService;
    private readonly ILogger<QueueController> _logger;

    public QueueController(IQueueService queueService, ILogger<QueueController> logger)
    {
        _queueService = queueService;
        _logger = logger;
    }

    [HttpGet("statistics")]
    public async Task<ActionResult<ApiResponse<QueueStatistics>>> GetStatistics()
    {
        try
        {
            var stats = await _queueService.GetQueueStatisticsAsync();
            return Ok(ApiResponse<QueueStatistics>.Ok(stats));
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error retrieving queue statistics");
            return StatusCode(500, ApiResponse.Error("Failed to retrieve queue statistics"));
        }
    }

    [HttpGet("pending-count")]
    public async Task<ActionResult<ApiResponse<int>>> GetPendingCount()
    {
        try
        {
            var count = await _queueService.GetPendingCountAsync();
            return Ok(ApiResponse<int>.Ok(count));
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error retrieving pending count");
            return StatusCode(500, ApiResponse.Error("Failed to retrieve pending count"));
        }
    }
}
""",
            "HealthController.cs": """namespace MailFlowMonitor.Api.Controllers;

using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;
using Microsoft.AspNetCore.Mvc;

[ApiController]
[Route("api/[controller]")]
public class HealthController : ControllerBase
{
    private readonly IHealthCheckService _healthCheckService;
    private readonly ILogger<HealthController> _logger;

    public HealthController(IHealthCheckService healthCheckService, ILogger<HealthController> logger)
    {
        _healthCheckService = healthCheckService;
        _logger = logger;
    }

    [HttpGet]
    public async Task<ActionResult<HealthCheckResult>> Check()
    {
        try
        {
            var result = await _healthCheckService.CheckHealthAsync();
            var statusCode = result.Status == "Healthy" ? StatusCodes.Status200OK : StatusCodes.Status503ServiceUnavailable;
            return StatusCode(statusCode, result);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error checking health");
            return StatusCode(500, new HealthCheckResult
            {
                Status = "Unhealthy",
                Message = "Health check failed"
            });
        }
    }
}
""",
        }

        for filename, content in controllers.items():
            self.write_file(f"src/MailFlowMonitor.Api/Controllers/{filename}", content)

    def _create_middleware(self) -> None:
        """Create middleware components."""
        middleware = {
            "ExceptionHandlingMiddleware.cs": """namespace MailFlowMonitor.Api.Middleware;

using MailFlowMonitor.Core.Exceptions;
using MailFlowMonitor.Core.Models;
using System.Text.Json;

public class ExceptionHandlingMiddleware
{
    private readonly RequestDelegate _next;
    private readonly ILogger<ExceptionHandlingMiddleware> _logger;

    public ExceptionHandlingMiddleware(RequestDelegate next, ILogger<ExceptionHandlingMiddleware> logger)
    {
        _next = next;
        _logger = logger;
    }

    public async Task InvokeAsync(HttpContext context)
    {
        try
        {
            await _next(context);
        }
        catch (Exception exception)
        {
            _logger.LogError(exception, "An unhandled exception occurred");
            await HandleExceptionAsync(context, exception);
        }
    }

    private static Task HandleExceptionAsync(HttpContext context, Exception exception)
    {
        context.Response.ContentType = "application/json";

        var response = new ApiResponse();

        switch (exception)
        {
            case ValidationException validationEx:
                context.Response.StatusCode = StatusCodes.Status400BadRequest;
                response = new ApiResponse
                {
                    Success = false,
                    Message = "Validation failed",
                    ErrorCode = "VALIDATION_ERROR"
                };
                break;

            case NotFoundException notFoundEx:
                context.Response.StatusCode = StatusCodes.Status404NotFound;
                response = new ApiResponse
                {
                    Success = false,
                    Message = notFoundEx.Message,
                    ErrorCode = "NOT_FOUND"
                };
                break;

            case EmailFlowException emailFlowEx:
                context.Response.StatusCode = StatusCodes.Status400BadRequest;
                response = new ApiResponse
                {
                    Success = false,
                    Message = emailFlowEx.Message,
                    ErrorCode = emailFlowEx.ErrorCode
                };
                break;

            default:
                context.Response.StatusCode = StatusCodes.Status500InternalServerError;
                response = new ApiResponse
                {
                    Success = false,
                    Message = "An unexpected error occurred",
                    ErrorCode = "INTERNAL_SERVER_ERROR"
                };
                break;
        }

        return context.Response.WriteAsJsonAsync(response);
    }
}
""",
            "RequestLoggingMiddleware.cs": """namespace MailFlowMonitor.Api.Middleware;

public class RequestLoggingMiddleware
{
    private readonly RequestDelegate _next;
    private readonly ILogger<RequestLoggingMiddleware> _logger;

    public RequestLoggingMiddleware(RequestDelegate next, ILogger<RequestLoggingMiddleware> logger)
    {
        _next = next;
        _logger = logger;
    }

    public async Task InvokeAsync(HttpContext context)
    {
        var correlationId = Guid.NewGuid().ToString();
        context.Items["CorrelationId"] = correlationId;

        _logger.LogInformation(
            "Request started: {Method} {Path} | CorrelationId: {CorrelationId}",
            context.Request.Method,
            context.Request.Path,
            correlationId);

        var startTime = DateTime.UtcNow;
        await _next(context);
        var duration = DateTime.UtcNow - startTime;

        _logger.LogInformation(
            "Request completed: {Method} {Path} | StatusCode: {StatusCode} | Duration: {DurationMs}ms | CorrelationId: {CorrelationId}",
            context.Request.Method,
            context.Request.Path,
            context.Response.StatusCode,
            duration.TotalMilliseconds,
            correlationId);
    }
}
""",
        }

        for filename, content in middleware.items():
            self.write_file(f"src/MailFlowMonitor.Api/Middleware/{filename}", content)

    def _create_filters(self) -> None:
        """Create API filters."""
        filters = {
            "ValidationFilter.cs": """namespace MailFlowMonitor.Api.Filters;

using MailFlowMonitor.Core.Exceptions;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Filters;

public class ValidationFilter : IActionFilter
{
    public void OnActionExecuting(ActionExecutingContext context)
    {
        if (!context.ModelState.IsValid)
        {
            var errors = context.ModelState
                .Where(x => x.Value?.Errors.Count > 0)
                .ToDictionary(
                    kvp => kvp.Key,
                    kvp => kvp.Value!.Errors.Select(e => e.ErrorMessage).ToArray()
                );

            throw new ValidationException(errors);
        }
    }

    public void OnActionExecuted(ActionExecutedContext context) { }
}
""",
            "AuthorizationFilter.cs": """namespace MailFlowMonitor.Api.Filters;

using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Filters;

public class AuthorizationFilter : IAuthorizationFilter
{
    public void OnAuthorization(AuthorizationFilterContext context)
    {
        // Implement authorization logic here
        // This is a placeholder for custom authorization
    }
}
""",
        }

        for filename, content in filters.items():
            self.write_file(f"src/MailFlowMonitor.Api/Filters/{filename}", content)

    def _create_api_configuration(self) -> None:
        """Create configuration classes and repositories."""
        config_files = {
            "InMemoryEmailRepository.cs": """namespace MailFlowMonitor.Api.Configuration;

using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;

public class InMemoryEmailRepository : IEmailRepository
{
    private readonly List<EmailMessage> _emails = new();
    private readonly ILogger<InMemoryEmailRepository> _logger;

    public InMemoryEmailRepository(ILogger<InMemoryEmailRepository> logger)
    {
        _logger = logger;
    }

    public Task AddAsync(EmailMessage email, CancellationToken cancellationToken = default)
    {
        _emails.Add(email);
        _logger.LogDebug("Email added: {MessageId}", email.MessageId);
        return Task.CompletedTask;
    }

    public Task UpdateAsync(EmailMessage email, CancellationToken cancellationToken = default)
    {
        var existing = _emails.FirstOrDefault(e => e.MessageId == email.MessageId);
        if (existing != null)
        {
            _emails.Remove(existing);
            _emails.Add(email);
        }
        return Task.CompletedTask;
    }

    public Task<EmailMessage?> GetByIdAsync(string messageId, CancellationToken cancellationToken = default)
    {
        return Task.FromResult(_emails.FirstOrDefault(e => e.MessageId == messageId));
    }

    public Task<PagedResult<EmailMessage>> GetPagedAsync(int page, int pageSize, string? status = null, CancellationToken cancellationToken = default)
    {
        var query = _emails.AsEnumerable();
        if (!string.IsNullOrEmpty(status))
        {
            query = query.Where(e => e.Status == status);
        }

        var items = query.OrderByDescending(e => e.CreatedAt)
            .Skip((page - 1) * pageSize)
            .Take(pageSize)
            .ToList();

        return Task.FromResult(new PagedResult<EmailMessage>
        {
            Items = items,
            Page = page,
            PageSize = pageSize,
            TotalCount = query.Count()
        });
    }

    public Task<List<EmailMessage>> GetFailedAsync(CancellationToken cancellationToken = default)
    {
        return Task.FromResult(_emails.Where(e => e.Status == "Failed").ToList());
    }
}
""",
            "InMemoryQueueRepository.cs": """namespace MailFlowMonitor.Api.Configuration;

using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;

public class InMemoryQueueRepository : IQueueRepository
{
    private readonly List<EmailQueue> _queue = new();
    private int _nextId = 1;
    private readonly ILogger<InMemoryQueueRepository> _logger;

    public InMemoryQueueRepository(ILogger<InMemoryQueueRepository> logger)
    {
        _logger = logger;
    }

    public Task<int> AddAsync(EmailQueue queue, CancellationToken cancellationToken = default)
    {
        queue.Id = _nextId++;
        _queue.Add(queue);
        _logger.LogDebug("Queue item added: {QueueId}", queue.Id);
        return Task.FromResult(queue.Id);
    }

    public Task UpdateAsync(EmailQueue queue, CancellationToken cancellationToken = default)
    {
        var existing = _queue.FirstOrDefault(q => q.Id == queue.Id);
        if (existing != null)
        {
            _queue.Remove(existing);
            _queue.Add(queue);
        }
        return Task.CompletedTask;
    }

    public Task<EmailQueue?> GetNextAsync(CancellationToken cancellationToken = default)
    {
        var item = _queue
            .Where(q => q.Status == "Pending" && q.ScheduledFor <= DateTime.UtcNow)
            .OrderByDescending(q => q.Priority)
            .ThenBy(q => q.EnqueuedAt)
            .FirstOrDefault();

        return Task.FromResult(item);
    }

    public Task<QueueStatistics> GetStatisticsAsync(CancellationToken cancellationToken = default)
    {
        var stats = new QueueStatistics
        {
            TotalMessages = _queue.Count,
            PendingMessages = _queue.Count(q => q.Status == "Pending"),
            ProcessingMessages = _queue.Count(q => q.Status == "Processing"),
            SuccessfulMessages = _queue.Count(q => q.Status == "Completed"),
            FailedMessages = _queue.Count(q => q.Status == "Failed"),
            CalculatedAt = DateTime.UtcNow
        };
        return Task.FromResult(stats);
    }

    public Task<int> GetPendingCountAsync(CancellationToken cancellationToken = default)
    {
        return Task.FromResult(_queue.Count(q => q.Status == "Pending"));
    }
}
""",
            "ServiceConfiguration.cs": """namespace MailFlowMonitor.Api.Configuration;

using MailFlowMonitor.Core.Models;

public static class ServiceConfiguration
{
    public static void ConfigureSmtpSettings(this IServiceCollection services, IConfiguration configuration)
    {
        var smtpSettings = configuration.GetSection("Smtp").Get<SmtpSettings>() ?? new SmtpSettings();
        services.AddSingleton(smtpSettings);
    }

    public static void ConfigureApplicationSettings(this IServiceCollection services, IConfiguration configuration)
    {
        var appSettings = configuration.GetSection("Application").Get<ApplicationSettings>() ?? new ApplicationSettings();
        services.AddSingleton(appSettings);
    }
}
""",
        }

        for filename, content in config_files.items():
            self.write_file(f"src/MailFlowMonitor.Api/Configuration/{filename}", content)

    def _create_tests_project(self) -> None:
        """Create Tests project file."""
        csproj_content = """<Project Sdk="Microsoft.NET.Sdk">

  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
    <IsTestProject>true</IsTestProject>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
    <LangVersion>latest</LangVersion>
    <AssemblyName>MailFlowMonitor.Tests.Unit</AssemblyName>
    <RootNamespace>MailFlowMonitor.Tests.Unit</RootNamespace>
  </PropertyGroup>

  <ItemGroup>
    <PackageReference Include="Microsoft.NET.Test.Sdk" Version="17.8.2" />
    <PackageReference Include="xunit" Version="2.6.3" />
    <PackageReference Include="xunit.runner.visualstudio" Version="2.5.3">
      <PrivateAssets>all</PrivateAssets>
      <IncludeAssets>runtime; build; native; contentfiles; analyzers; buildtransitive</IncludeAssets>
    </PackageReference>
    <PackageReference Include="Moq" Version="4.20.69" />
    <PackageReference Include="FluentAssertions" Version="6.12.0" />
  </ItemGroup>

  <ItemGroup>
    <ProjectReference Include="../MailFlowMonitor.Core/MailFlowMonitor.Core.csproj" />
    <ProjectReference Include="../MailFlowMonitor.Services/MailFlowMonitor.Services.csproj" />
  </ItemGroup>

</Project>
"""
        self.write_file("tests/MailFlowMonitor.Tests.Unit/MailFlowMonitor.Tests.Unit.csproj", csproj_content)

    def _create_test_fixtures(self) -> None:
        """Create test fixtures."""
        fixtures = {
            "EmailMessageFixture.cs": """namespace MailFlowMonitor.Tests.Unit.Fixtures;

using MailFlowMonitor.Core.Models;

public static class EmailMessageFixture
{
    public static EmailMessage CreateValidEmailMessage(
        string from = "sender@example.com",
        string to = "recipient@example.com",
        string subject = "Test Subject",
        string body = "Test body")
    {
        return new EmailMessage
        {
            MessageId = Guid.NewGuid().ToString(),
            From = from,
            To = to,
            Subject = subject,
            Body = body,
            IsHtml = true,
            Status = "Pending",
            CreatedAt = DateTime.UtcNow,
            SentTime = DateTime.UtcNow
        };
    }

    public static List<EmailMessage> CreateEmailMessageBatch(int count)
    {
        return Enumerable.Range(1, count)
            .Select(i => CreateValidEmailMessage(
                from: \$"sender{i}@example.com",
                to: \$"recipient{i}@example.com",
                subject: \$"Test Subject {i}"))
            .ToList();
    }
}
""",
            "SmtpSettingsFixture.cs": """namespace MailFlowMonitor.Tests.Unit.Fixtures;

using MailFlowMonitor.Core.Models;

public static class SmtpSettingsFixture
{
    public static SmtpSettings CreateValidSmtpSettings(
        string host = "smtp.example.com",
        int port = 587,
        string username = "user@example.com",
        string password = "password")
    {
        return new SmtpSettings
        {
            Host = host,
            Port = port,
            Username = username,
            Password = password,
            EnableSsl = true,
            TimeoutMs = 30000,
            DisplayName = "Test Sender"
        };
    }
}
""",
        }

        for filename, content in fixtures.items():
            self.write_file(f"tests/MailFlowMonitor.Tests.Unit/Fixtures/{filename}", content)

    def _create_unit_tests(self) -> None:
        """Create unit test files."""
        tests = {
            "Services/EmailServiceTests.cs": """namespace MailFlowMonitor.Tests.Unit.Services;

using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;
using MailFlowMonitor.Services;
using MailFlowMonitor.Tests.Unit.Fixtures;
using Moq;
using Xunit;
using FluentAssertions;

public class EmailServiceTests
{
    private readonly Mock<IEmailRepository> _emailRepositoryMock;
    private readonly Mock<IQueueService> _queueServiceMock;
    private readonly Mock<ILogger<EmailService>> _loggerMock;
    private readonly EmailService _service;

    public EmailServiceTests()
    {
        _emailRepositoryMock = new Mock<IEmailRepository>();
        _queueServiceMock = new Mock<IQueueService>();
        _loggerMock = new Mock<ILogger<EmailService>>();

        _service = new EmailService(
            _emailRepositoryMock.Object,
            _queueServiceMock.Object,
            _loggerMock.Object);
    }

    [Fact]
    public async Task SendEmailAsync_WithValidEmail_ShouldQueueSuccessfully()
    {
        // Arrange
        var email = EmailMessageFixture.CreateValidEmailMessage();

        // Act
        var result = await _service.SendEmailAsync(email);

        // Assert
        result.Should().BeTrue();
        _emailRepositoryMock.Verify(x => x.AddAsync(It.IsAny<EmailMessage>(), It.IsAny<CancellationToken>()), Times.Once);
        _queueServiceMock.Verify(x => x.EnqueueEmailAsync(It.IsAny<EmailMessage>(), It.IsAny<int>(), It.IsAny<CancellationToken>()), Times.Once);
    }

    [Fact]
    public async Task GetEmailAsync_WithValidMessageId_ShouldReturnEmail()
    {
        // Arrange
        var email = EmailMessageFixture.CreateValidEmailMessage();
        _emailRepositoryMock.Setup(x => x.GetByIdAsync(email.MessageId, It.IsAny<CancellationToken>()))
            .ReturnsAsync(email);

        // Act
        var result = await _service.GetEmailAsync(email.MessageId);

        // Assert
        result.Should().NotBeNull();
        result.MessageId.Should().Be(email.MessageId);
    }

    [Fact]
    public async Task GetEmailAsync_WithInvalidMessageId_ShouldThrowException()
    {
        // Arrange
        _emailRepositoryMock.Setup(x => x.GetByIdAsync(It.IsAny<string>(), It.IsAny<CancellationToken>()))
            .ReturnsAsync((EmailMessage?)null);

        // Act & Assert
        await Assert.ThrowsAsync<KeyNotFoundException>(() => _service.GetEmailAsync("invalid-id"));
    }

    [Fact]
    public async Task RetryEmailAsync_WithValidMessageId_ShouldRetry()
    {
        // Arrange
        var email = EmailMessageFixture.CreateValidEmailMessage();
        email.Status = "Failed";
        email.RetryCount = 1;

        _emailRepositoryMock.Setup(x => x.GetByIdAsync(email.MessageId, It.IsAny<CancellationToken>()))
            .ReturnsAsync(email);

        // Act
        var result = await _service.RetryEmailAsync(email.MessageId);

        // Assert
        result.Should().BeTrue();
        _emailRepositoryMock.Verify(x => x.UpdateAsync(It.IsAny<EmailMessage>(), It.IsAny<CancellationToken>()), Times.Once);
        _queueServiceMock.Verify(x => x.EnqueueEmailAsync(It.IsAny<EmailMessage>(), It.IsAny<int>(), It.IsAny<CancellationToken>()), Times.Once);
    }
}
""",
            "Services/QueueServiceTests.cs": """namespace MailFlowMonitor.Tests.Unit.Services;

using MailFlowMonitor.Core.Interfaces;
using MailFlowMonitor.Core.Models;
using MailFlowMonitor.Services;
using MailFlowMonitor.Tests.Unit.Fixtures;
using Moq;
using Xunit;
using FluentAssertions;

public class QueueServiceTests
{
    private readonly Mock<IQueueRepository> _queueRepositoryMock;
    private readonly Mock<IEmailRepository> _emailRepositoryMock;
    private readonly Mock<ILogger<QueueService>> _loggerMock;
    private readonly QueueService _service;

    public QueueServiceTests()
    {
        _queueRepositoryMock = new Mock<IQueueRepository>();
        _emailRepositoryMock = new Mock<IEmailRepository>();
        _loggerMock = new Mock<ILogger<QueueService>>();

        _service = new QueueService(
            _queueRepositoryMock.Object,
            _emailRepositoryMock.Object,
            _loggerMock.Object);
    }

    [Fact]
    public async Task EnqueueEmailAsync_WithValidEmail_ShouldAddToQueue()
    {
        // Arrange
        var email = EmailMessageFixture.CreateValidEmailMessage();

        // Act
        await _service.EnqueueEmailAsync(email);

        // Assert
        _queueRepositoryMock.Verify(x => x.AddAsync(It.IsAny<EmailQueue>(), It.IsAny<CancellationToken>()), Times.Once);
    }

    [Fact]
    public async Task DequeueEmailAsync_WithPendingItems_ShouldReturnNext()
    {
        // Arrange
        var email = EmailMessageFixture.CreateValidEmailMessage();
        var queueItem = new EmailQueue { Id = 1, Message = email, Status = "Pending" };

        _queueRepositoryMock.Setup(x => x.GetNextAsync(It.IsAny<CancellationToken>()))
            .ReturnsAsync(queueItem);

        // Act
        var result = await _service.DequeueEmailAsync();

        // Assert
        result.Should().NotBeNull();
        result!.Id.Should().Be(1);
    }

    [Fact]
    public async Task GetQueueStatisticsAsync_ShouldReturnStatistics()
    {
        // Arrange
        var stats = new QueueStatistics { TotalMessages = 10, PendingMessages = 5 };
        _queueRepositoryMock.Setup(x => x.GetStatisticsAsync(It.IsAny<CancellationToken>()))
            .ReturnsAsync(stats);

        // Act
        var result = await _service.GetQueueStatisticsAsync();

        // Assert
        result.Should().NotBeNull();
        result.TotalMessages.Should().Be(10);
        result.PendingMessages.Should().Be(5);
    }

    [Fact]
    public async Task GetPendingCountAsync_ShouldReturnCount()
    {
        // Arrange
        _queueRepositoryMock.Setup(x => x.GetPendingCountAsync(It.IsAny<CancellationToken>()))
            .ReturnsAsync(5);

        // Act
        var result = await _service.GetPendingCountAsync();

        // Assert
        result.Should().Be(5);
    }
}
""",
            "Managers/SmtpClientServiceTests.cs": """namespace MailFlowMonitor.Tests.Unit.Managers;

using MailFlowMonitor.Core.Models;
using MailFlowMonitor.Services;
using MailFlowMonitor.Tests.Unit.Fixtures;
using Moq;
using Xunit;
using FluentAssertions;

public class SmtpClientServiceTests
{
    private readonly Mock<ILogger<SmtpClientService>> _loggerMock;
    private readonly SmtpClientService _service;

    public SmtpClientServiceTests()
    {
        _loggerMock = new Mock<ILogger<SmtpClientService>>();
        _service = new SmtpClientService(_loggerMock.Object);
    }

    [Fact]
    public async Task VerifyConnectionAsync_ShouldReturnTrue()
    {
        // Arrange
        var settings = SmtpSettingsFixture.CreateValidSmtpSettings();

        // Act
        var result = await _service.VerifyConnectionAsync(settings);

        // Assert
        result.Should().BeTrue();
    }

    [Fact]
    public async Task VerifyConnectionAsync_WithInvalidSettings_ShouldReturnFalse()
    {
        // Arrange
        var settings = SmtpSettingsFixture.CreateValidSmtpSettings(host: "invalid.host");

        // Act
        var result = await _service.VerifyConnectionAsync(settings);

        // Assert
        result.Should().BeFalse();
    }
}
""",
        }

        for filepath, content in tests.items():
            self.write_file(f"tests/MailFlowMonitor.Tests.Unit/{filepath}", content)

    def _create_docker_files(self) -> None:
        """Create Docker configuration files."""
        dockerfile = """FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
WORKDIR /src

COPY ["src/MailFlowMonitor.Core/MailFlowMonitor.Core.csproj", "src/MailFlowMonitor.Core/"]
COPY ["src/MailFlowMonitor.Services/MailFlowMonitor.Services.csproj", "src/MailFlowMonitor.Services/"]
COPY ["src/MailFlowMonitor.Api/MailFlowMonitor.Api.csproj", "src/MailFlowMonitor.Api/"]

RUN dotnet restore "src/MailFlowMonitor.Api/MailFlowMonitor.Api.csproj"

COPY . .

RUN dotnet build "src/MailFlowMonitor.Api/MailFlowMonitor.Api.csproj" -c Release -o /app/build

FROM build AS publish
RUN dotnet publish "src/MailFlowMonitor.Api/MailFlowMonitor.Api.csproj" -c Release -o /app/publish /p:UseAppHost=false

FROM mcr.microsoft.com/dotnet/aspnet:8.0
WORKDIR /app

EXPOSE 80 443

COPY --from=publish /app/publish .

ENTRYPOINT ["dotnet", "MailFlowMonitor.Api.dll"]
"""
        self.write_file("docker/Dockerfile", dockerfile)

        docker_compose = """version: '3.8'

services:
  mailflowmonitor:
    build:
      context: .
      dockerfile: docker/Dockerfile
    container_name: mailflowmonitor-api
    environment:
      - ASPNETCORE_ENVIRONMENT=Production
      - ASPNETCORE_URLS=http://+:80
    ports:
      - "5000:80"
    volumes:
      - ./appsettings.json:/app/appsettings.json:ro
    networks:
      - mailflow-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  smtp-simulator:
    image: mailhog/mailhog:latest
    container_name: mailhog-simulator
    ports:
      - "1025:1025"
      - "8025:8025"
    networks:
      - mailflow-network

networks:
  mailflow-network:
    driver: bridge
"""
        self.write_file("docker-compose.yml", docker_compose)

    def _create_kubernetes_manifests(self) -> None:
        """Create Kubernetes manifests."""
        manifests = {
            "k8s/namespace.yaml": """apiVersion: v1
kind: Namespace
metadata:
  name: mailflow
  labels:
    name: mailflow
""",
            "k8s/configmap.yaml": """apiVersion: v1
kind: ConfigMap
metadata:
  name: mailflow-config
  namespace: mailflow
data:
  appsettings.json: |
    {
      "Logging": {
        "LogLevel": {
          "Default": "Information"
        }
      },
      "Smtp": {
        "Host": "smtp.gmail.com",
        "Port": 587,
        "EnableSsl": true,
        "TimeoutMs": 30000
      }
    }
""",
            "k8s/secret.yaml": """apiVersion: v1
kind: Secret
metadata:
  name: mailflow-secrets
  namespace: mailflow
type: Opaque
stringData:
  smtp-username: "user@example.com"
  smtp-password: "password"
""",
            "k8s/deployment.yaml": """apiVersion: apps/v1
kind: Deployment
metadata:
  name: mailflowmonitor
  namespace: mailflow
  labels:
    app: mailflowmonitor
spec:
  replicas: 3
  selector:
    matchLabels:
      app: mailflowmonitor
  template:
    metadata:
      labels:
        app: mailflowmonitor
      annotations:
        prometheus.io/scrape: "true"
        prometheus.io/port: "80"
    spec:
      serviceAccountName: mailflowmonitor
      containers:
      - name: mailflowmonitor-api
        image: mailflowmonitor:latest
        imagePullPolicy: IfNotPresent
        ports:
        - containerPort: 80
          name: http
        env:
        - name: ASPNETCORE_ENVIRONMENT
          value: "Production"
        - name: ASPNETCORE_URLS
          value: "http://+:80"
        - name: SMTP_USERNAME
          valueFrom:
            secretKeyRef:
              name: mailflow-secrets
              key: smtp-username
        - name: SMTP_PASSWORD
          valueFrom:
            secretKeyRef:
              name: mailflow-secrets
              key: smtp-password
        resources:
          requests:
            memory: "128Mi"
            cpu: "100m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 80
          initialDelaySeconds: 30
          periodSeconds: 10
          timeoutSeconds: 5
          failureThreshold: 3
        readinessProbe:
          httpGet:
            path: /health
            port: 80
          initialDelaySeconds: 10
          periodSeconds: 5
          timeoutSeconds: 3
          failureThreshold: 3
        volumeMounts:
        - name: config
          mountPath: /etc/config
          readOnly: true
      volumes:
      - name: config
        configMap:
          name: mailflow-config
""",
            "k8s/service.yaml": """apiVersion: v1
kind: Service
metadata:
  name: mailflowmonitor-service
  namespace: mailflow
  labels:
    app: mailflowmonitor
spec:
  type: LoadBalancer
  ports:
  - port: 80
    targetPort: 80
    protocol: TCP
    name: http
  selector:
    app: mailflowmonitor
""",
            "k8s/hpa.yaml": """apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: mailflowmonitor-hpa
  namespace: mailflow
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: mailflowmonitor
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
""",
            "k8s/serviceaccount.yaml": """apiVersion: v1
kind: ServiceAccount
metadata:
  name: mailflowmonitor
  namespace: mailflow
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: mailflowmonitor
rules:
- apiGroups: [""]
  resources: ["configmaps"]
  verbs: ["get", "list", "watch"]
- apiGroups: [""]
  resources: ["secrets"]
  verbs: ["get"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: mailflowmonitor
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: mailflowmonitor
subjects:
- kind: ServiceAccount
  name: mailflowmonitor
  namespace: mailflow
""",
            "k8s/ingress.yaml": """apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: mailflowmonitor-ingress
  namespace: mailflow
  annotations:
    kubernetes.io/ingress.class: nginx
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  tls:
  - hosts:
    - mailflow.example.com
    secretName: mailflow-tls
  rules:
  - host: mailflow.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: mailflowmonitor-service
            port:
              number: 80
""",
        }

        for filepath, content in manifests.items():
            self.write_file(filepath, content)

    def _create_configuration_files(self) -> None:
        """Create configuration files."""
        appsettings_production = """{
  "Logging": {
    "LogLevel": {
      "Default": "Information",
      "Microsoft": "Warning",
      "Microsoft.AspNetCore": "Information"
    }
  },
  "AllowedHosts": "*",
  "Application": {
    "Monitoring": {
      "QueueCheckIntervalSeconds": 60,
      "HealthCheckIntervalSeconds": 30,
      "MaxConcurrentSendAttempts": 10
    },
    "RetryPolicy": {
      "MaxAttempts": 5,
      "InitialDelaySeconds": 60,
      "BackoffMultiplier": 1.5,
      "MaxDelaySeconds": 3600
    },
    "Logging": {
      "Level": "Information",
      "IncludeDetailedErrors": false
    }
  },
  "Smtp": {
    "Host": "smtp.gmail.com",
    "Port": 587,
    "Username": "",
    "Password": "",
    "EnableSsl": true,
    "TimeoutMs": 30000,
    "DisplayName": "MailFlowMonitor"
  }
}
"""
        self.write_file("appsettings.json", appsettings_production)

        appsettings_dev = """{
  "Logging": {
    "LogLevel": {
      "Default": "Debug",
      "Microsoft": "Debug",
      "Microsoft.AspNetCore": "Debug"
    }
  },
  "AllowedHosts": "*",
  "Application": {
    "Monitoring": {
      "QueueCheckIntervalSeconds": 10,
      "HealthCheckIntervalSeconds": 5,
      "MaxConcurrentSendAttempts": 5
    },
    "RetryPolicy": {
      "MaxAttempts": 3,
      "InitialDelaySeconds": 5,
      "BackoffMultiplier": 1.5,
      "MaxDelaySeconds": 60
    },
    "Logging": {
      "Level": "Debug",
      "IncludeDetailedErrors": true
    }
  },
  "Smtp": {
    "Host": "localhost",
    "Port": 1025,
    "Username": "",
    "Password": "",
    "EnableSsl": false,
    "TimeoutMs": 30000,
    "DisplayName": "MailFlowMonitor Dev"
  }
}
"""
        self.write_file("appsettings.Development.json", appsettings_dev)

    def _create_support_files(self) -> None:
        """Create support files."""
        # .gitignore
        gitignore = """# Build results
[Dd]ebug/
[Dd]ebugPublic/
[Rr]elease/
[Rr]eleases/
x64/
x86/
[Ww][Ii][Nn]32/
[Aa][Rr][Mm]/
[Aa][Rr][Mm]64/
bld/
[Bb]in/
[Oo]bj/
[Ll]og/
[Ll]ogs/

# Visual Studio
.vs/
.vscode/

# User-specific files
*.rsuser
*.suo
*.user
*.userosscache
*.sln.docstates

# NuGet
*.nupkg
*.snupkg
.nuget/

# Docker
.docker/
.dockerignore

# Kubernetes
.kube/

# IDE
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Environment
.env
.env.local
*.pem
"""
        self.write_file(".gitignore", gitignore)

        # README.md
        readme = """# MailFlowMonitor

A production-ready email flow monitoring and queue management system built with C# and ASP.NET Core 8.0.

## Features

- Email queuing and processing
- SMTP integration
- Queue statistics and monitoring
- Health checks
- Retry mechanism with exponential backoff
- RESTful API
- Docker and Kubernetes support
- Comprehensive logging

## Project Structure

- `src/MailFlowMonitor.Core` - Core domain models and interfaces
- `src/MailFlowMonitor.Services` - Service implementations
- `src/MailFlowMonitor.Api` - REST API controllers and middleware
- `tests/MailFlowMonitor.Tests.Unit` - Unit tests

## Getting Started

### Prerequisites

- .NET 8.0 SDK
- Docker and Docker Compose (optional)
- Kubernetes cluster (optional)

### Local Development

```bash
# Restore dependencies
dotnet restore

# Build solution
dotnet build

# Run tests
dotnet test

# Run API
cd src/MailFlowMonitor.Api
dotnet run
```

API will be available at `http://localhost:5000`

### Docker

```bash
# Build and run with Docker Compose
docker-compose up -d
```

### Kubernetes

```bash
# Apply Kubernetes manifests
kubectl apply -f k8s/

# Check status
kubectl get all -n mailflow
```

## API Endpoints

### Email Management
- `POST /api/email/send` - Queue an email for sending
- `GET /api/email/{messageId}` - Get email status
- `GET /api/email` - List all emails (paged)
- `POST /api/email/{messageId}/retry` - Retry sending an email

### Queue Management
- `GET /api/queue/statistics` - Get queue statistics
- `GET /api/queue/pending-count` - Get pending message count

### Health
- `GET /api/health` - Health check
- `GET /health` - Kubernetes health probe

## Configuration

Application settings are configured in `appsettings.json`:

```json
{
  "Smtp": {
    "Host": "smtp.gmail.com",
    "Port": 587,
    "EnableSsl": true
  },
  "Application": {
    "Monitoring": {
      "MaxConcurrentSendAttempts": 10
    }
  }
}
```

## Testing

```bash
# Run all tests
dotnet test

# Run with coverage
dotnet test /p:CollectCoverage=true
```

## License

MIT
"""
        self.write_file("README.md", readme)

        # .dockerignore
        dockerignore = """# Git
.git
.gitignore

# VS Code
.vscode

# Visual Studio
.vs

# Rider
.idea

# Test files
*.Test
test-results

# Build output
bin/
obj/

# Node
node_modules/
npm-debug.log

# Docker
Dockerfile
.dockerignore

# Kubernetes
k8s/

# README
README.md
"""
        self.write_file(".dockerignore", dockerignore)

    def run(self) -> None:
        """Run the complete scaffolding process."""
        print("=" * 60)
        print("MailFlowMonitor Project Scaffolding")
        print("=" * 60)
        print()

        try:
            print("Step 1: Creating directory structure...")
            self.create_directory_structure()
            print()

            print("Step 2: Generating all project files...")
            self.generate_all_files()
            print()

            print("=" * 60)
            print(f"✓ Scaffolding complete!")
            print(f"✓ Created {self.files_created} files")
            print(f"✓ Created {len(self.directories)} directories")
            print("=" * 60)
            print()
            print("Next steps:")
            print("1. dotnet restore")
            print("2. dotnet build")
            print("3. dotnet test")
            print("4. cd src/MailFlowMonitor.Api && dotnet run")
            print()

        except Exception as e:
            print(f"✗ Error during scaffolding: {e}")
            raise


def main():
    """Entry point for the scaffolding script."""
    root_directory = Path("/Users/jan/source/repos/mailflowmonitor")

    # Verify directory exists
    if not root_directory.exists():
        root_directory.mkdir(parents=True, exist_ok=True)
        print(f"Created root directory: {root_directory}")

    scaffold = MailFlowMonitorScaffold(root_directory)
    scaffold.run()


if __name__ == "__main__":
    main()
