FROM mcr.microsoft.com/dotnet/aspnet:10.0 AS base
WORKDIR /app
EXPOSE 5000

FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
WORKDIR /src
COPY ["global.json", "."]
COPY ["nuget.config", "."]
COPY ["src/MailFlowMonitor.Api/MailFlowMonitor.Api.csproj", "src/MailFlowMonitor.Api/"]
COPY ["src/MailFlowMonitor.Services/MailFlowMonitor.Services.csproj", "src/MailFlowMonitor.Services/"]
COPY ["src/MailFlowMonitor.Core/MailFlowMonitor.Core.csproj", "src/MailFlowMonitor.Core/"]
RUN dotnet restore "src/MailFlowMonitor.Api/MailFlowMonitor.Api.csproj"

COPY . .
WORKDIR "/src/src/MailFlowMonitor.Api"
RUN dotnet build "MailFlowMonitor.Api.csproj" -c Release -o /app/build

FROM build AS publish
RUN dotnet publish "MailFlowMonitor.Api.csproj" -c Release -o /app/publish

FROM base AS final
WORKDIR /app
COPY --from=publish /app/publish .

# Health check
HEALTHCHECK --interval=30s --timeout=10s --retries=3 --start-period=40s \
    CMD curl -f http://localhost:5000/api/health || exit 1

ENTRYPOINT ["dotnet", "MailFlowMonitor.Api.dll"]
