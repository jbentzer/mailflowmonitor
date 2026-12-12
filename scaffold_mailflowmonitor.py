#!/usr/bin/env python3
"""
MailFlowMonitor Complete Scaffolding Script
Generates all C# source files and configuration for the project

Usage: python3 scaffold_mailflowmonitor.py
"""

import os
from pathlib import Path
from typing import Dict

BASE_DIR = Path("/Users/jan/source/repos/mailflowmonitor")

def create_directories():
    """Create all required directories"""
    dirs = [
        "src/MailFlowMonitor.Core/Models",
        "src/MailFlowMonitor.Core/Interfaces",
        "src/MailFlowMonitor.Core/Exceptions",
        "src/MailFlowMonitor.Services",
        "src/MailFlowMonitor.Api/Controllers",
        "src/MailFlowMonitor.Api/Middleware",
        "src/MailFlowMonitor.Api/Filters",
        "tests/MailFlowMonitor.Tests.Unit/Services",
        "tests/MailFlowMonitor.Tests.Unit/Managers",
        "docker",
        "k8s"
    ]

    for d in dirs:
        (BASE_DIR / d).mkdir(parents=True, exist_ok=True)
        print(f"Created directory: {d}")

def create_files(files_dict: Dict[str, str]):
    """Create all files from dictionary"""
    for path, content in files_dict.items():
        file_path = BASE_DIR / path
        file_path.write_text(content, encoding='utf-8')
        print(f"Created file: {path}")

def get_csproj_files() -> Dict[str, str]:
    """Return all .csproj file contents"""
    return {
        "src/MailFlowMonitor.Core/MailFlowMonitor.Core.csproj": """<Project Sdk="Microsoft.NET.Sdk">

  <ItemGroup>
    <PackageReference Include="Microsoft.Extensions.Configuration.Abstractions" Version="8.0.0" />
    <PackageReference Include="Microsoft.Extensions.DependencyInjection.Abstractions" Version="8.0.0" />
  </ItemGroup>

</Project>
""",
        "src/MailFlowMonitor.Services/MailFlowMonitor.Services.csproj": """<Project Sdk="Microsoft.NET.Sdk">

  <ItemGroup>
    <ProjectReference Include="../MailFlowMonitor.Core/MailFlowMonitor.Core.csproj" />
  </ItemGroup>

  <ItemGroup>
    <PackageReference Include="Microsoft.Exchange.WebServices" Version="2.2.1" />
    <PackageReference Include="Microsoft.Extensions.Logging.Abstractions" Version="8.0.0" />
    <PackageReference Include="Polly" Version="8.2.0" />
  </ItemGroup>

</Project>
""",
        "src/MailFlowMonitor.Api/MailFlowMonitor.Api.csproj": """<Project Sdk="Microsoft.NET.Sdk.Web">

  <ItemGroup>
    <ProjectReference Include="../MailFlowMonitor.Core/MailFlowMonitor.Core.csproj" />
    <ProjectReference Include="../MailFlowMonitor.Services/MailFlowMonitor.Services.csproj" />
  </ItemGroup>

  <ItemGroup>
    <PackageReference Include="Microsoft.AspNetCore.OpenApi" Version="8.0.0" />
    <PackageReference Include="Serilog" Version="4.0.0" />
    <PackageReference Include="Serilog.AspNetCore" Version="8.0.0" />
    <PackageReference Include="Serilog.Sinks.Console" Version="6.0.0" />
  </ItemGroup>

</Project>
""",
        "tests/MailFlowMonitor.Tests.Unit/MailFlowMonitor.Tests.Unit.csproj": """<Project Sdk="Microsoft.NET.Sdk">

  <ItemGroup>
    <ProjectReference Include="../../src/MailFlowMonitor.Core/MailFlowMonitor.Core.csproj" />
    <ProjectReference Include="../../src/MailFlowMonitor.Services/MailFlowMonitor.Services.csproj" />
  </ItemGroup>

  <ItemGroup>
    <PackageReference Include="Microsoft.NET.Test.Sdk" Version="17.8.0" />
    <PackageReference Include="xunit" Version="2.6.0" />
    <PackageReference Include="xunit.runner.visualstudio" Version="2.5.0">
      <PrivateAssets>all</PrivateAssets>
      <IncludeAssets>runtime; build; native; contentfiles; analyzers; buildtransitive</IncludeAssets>
    </PackageReference>
    <PackageReference Include="Moq" Version="4.20.0" />
  </ItemGroup>

</Project>
"""
    }

def get_docker_files() -> Dict[str, str]:
    """Return Docker configuration files"""
    return {
        "docker/Dockerfile": """FROM mcr.microsoft.com/dotnet/runtime:8.0 AS base
WORKDIR /app
EXPOSE 5000

FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
WORKDIR /src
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
HEALTHCHECK --interval=30s --timeout=10s --retries=3 --start-period=40s \\
    CMD curl -f http://localhost:5000/api/health || exit 1

ENTRYPOINT ["dotnet", "MailFlowMonitor.Api.dll"]
""",
        "docker/.dockerignore": """**/.classpath
**/.dockerignore
**/.env
**/.git
**/.gitignore
**/.project
**/.settings
**/.toolstarget
**/.vs
**/.vscode
**/*.*proj.user
**/*.dbmdl
**/*.jfm
**/azds.yaml
**/bin
**/charts
**/docker-compose*
**/Dockerfile*
**/node_modules
**/npm-debug.log
**/obj
**/secrets.dev.yaml
**/values.dev.yaml
LICENSE
README.md
""",
        "docker-compose.yml": """version: '3.8'

services:
  mailflowmonitor:
    build:
      context: .
      dockerfile: docker/Dockerfile
    container_name: mailflowmonitor-prod
    ports:
      - "5000:5000"
    environment:
      ASPNETCORE_ENVIRONMENT: Production
      LOGGING_LEVEL: Information
    networks:
      - mailflow
    restart: unless-stopped

networks:
  mailflow:
    driver: bridge
""",
        "docker-compose.dev.yml": """version: '3.8'

services:
  mailflowmonitor:
    build:
      context: .
      dockerfile: docker/Dockerfile.dev
    container_name: mailflowmonitor-dev
    ports:
      - "5000:5000"
    environment:
      ASPNETCORE_ENVIRONMENT: Development
      LOGGING_LEVEL: Debug
    volumes:
      - ./src:/app/src
      - ./tests:/app/tests
    networks:
      - mailflow
    restart: unless-stopped

networks:
  mailflow:
    driver: bridge
"""
    }

def main():
    """Main scaffolding function"""
    print("MailFlowMonitor Project Scaffolding")
    print("=" * 50)

    try:
        print("\n1. Creating directories...")
        create_directories()

        print("\n2. Creating project files (.csproj)...")
        create_files(get_csproj_files())

        print("\n3. Creating Docker configuration...")
        create_files(get_docker_files())

        print("\n" + "=" * 50)
        print("Scaffolding complete!")
        print(f"Total files created: {sum(1 for _ in BASE_DIR.rglob('*') if _.is_file())}")
        print("\nNext steps:")
        print("1. cd /Users/jan/source/repos/mailflowmonitor")
        print("2. dotnet restore")
        print("3. dotnet build")
        print("4. dotnet run --project src/MailFlowMonitor.Api")

    except Exception as e:
        print(f"\nError during scaffolding: {e}")
        return 1

    return 0

if __name__ == "__main__":
    exit(main())
