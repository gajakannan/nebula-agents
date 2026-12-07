FROM node:22-bookworm-slim AS node
FROM mcr.microsoft.com/dotnet/sdk:10.0 AS dotnet
FROM python:3.12-slim
COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=dotnet /usr/share/dotnet /usr/share/dotnet
WORKDIR /workspace
COPY agents/scripts/requirements.txt /tmp/framework-requirements.txt
RUN pip install --no-cache-dir -r /tmp/framework-requirements.txt pytest-cov==7.1.0 \
    && apt-get update && apt-get install -y --no-install-recommends git libicu-dev \
    && rm -rf /var/lib/apt/lists/*
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PATH="/usr/share/dotnet:${PATH}" DOTNET_CLI_TELEMETRY_OPTOUT=1
USER 1000:1000
CMD ["python", "-m", "pytest", "scripts/kg/tests", "-q"]
