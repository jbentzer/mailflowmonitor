namespace MailFlowMonitor.Core.Exceptions;

public class SmtpException : Exception
{
    public SmtpException(string message) : base(message) { }
    public SmtpException(string message, Exception innerException) : base(message, innerException) { }
}

public class ExchangeException : Exception
{
    public ExchangeException(string message) : base(message) { }
    public ExchangeException(string message, Exception innerException) : base(message, innerException) { }
}

public class ConfigurationException : Exception
{
    public ConfigurationException(string message) : base(message) { }
    public ConfigurationException(string message, Exception innerException) : base(message, innerException) { }
}
