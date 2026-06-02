# Multi-stage Dockerfile for Python Playwright Test Automation Framework

# Build stage
FROM mcr.microsoft.com/playwright/python:v1.42.0 as builder

LABEL maintainer="Automation Team <automation@company.com>"
LABEL description="Python Playwright Test Automation Framework with Advanced Reporting"
LABEL version="2.0.0"

# Set build arguments
ARG BUILD_DATE
ARG VCS_REF
ARG VERSION=2.0.0

# Add labels
LABEL org.label-schema.build-date=$BUILD_DATE \
      org.label-schema.name="python-playwright-automation-framework" \
      org.label-schema.description="Python Playwright Test Automation Framework with Advanced Reporting" \
      org.label-schema.url="https://github.com/company/python-automation-framework" \
      org.label-schema.vcs-ref=$VCS_REF \
      org.label-schema.vcs-url="https://github.com/company/python-automation-framework" \
      org.label-schema.vendor="Company" \
      org.label-schema.version=$VERSION \
      org.label-schema.schema-version="1.0"

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright

# Install system dependencies for build
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Create wheel directory
WORKDIR /wheels

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --upgrade pip setuptools wheel && \
    pip wheel --wheel-dir /wheels -r requirements.txt

# Production stage
FROM mcr.microsoft.com/playwright/python:v1.42.0 as production

# Install additional system dependencies for advanced features
RUN apt-get update && apt-get install -y --no-install-recommends \
    # Video processing and reporting
    ffmpeg \
    # Network utilities
    netcat-openbsd \
    # Image processing
    libpng-dev \
    libjpeg-dev \
    # PDF generation
    wkhtmltopdf \
    # Database support
    sqlite3 \
    # Cleanup
    && rm -rf /var/lib/apt/lists/*

# Create non-root user for security
RUN groupadd --gid 1000 testuser && \
    useradd --uid 1000 --gid testuser --shell /bin/bash --create-home testuser

# Set working directory
WORKDIR /app

# Copy wheels and install dependencies
COPY --from=builder /wheels /wheels
RUN pip install --upgrade pip && \
    pip install --no-cache-dir --find-links /wheels -r /wheels/requirements.txt && \
    rm -rf /wheels

# Copy application code
COPY . .

# Create required directories
RUN mkdir -p logs reports reports/screenshots reports/allure-results reports/html && \
    chown -R testuser:testuser /app

# Switch to non-root user
USER testuser

# Set environment variables for Playwright
ENV PYTHONPATH=/app/src \
    BROWSER=chromium \
    HEADLESS=true \
    PARALLEL_THREADS=4 \
    ALLURE_RESULTS_DIR=/app/reports/allure-results \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
    PWDEBUG=0 \
    PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1

# Expose ports for report server and dashboard
EXPOSE 8080 8501

# Health check for Playwright
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD python -c "import playwright; print('Playwright Framework ready')" || exit 1

# Install Playwright browsers
RUN playwright install --with-deps

# Default command
CMD ["pytest", "--alluredir=reports/allure-results", "--html=reports/pytest-report.html", "--self-contained-html", "-n", "auto"]

# Development stage (for local development)
FROM production as development

# Switch back to root for development tools installation
USER root

# Install development dependencies
COPY requirements-dev.txt .
RUN pip install --no-cache-dir -r requirements-dev.txt

# Install additional development tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    vim \
    htop \
    tree \
    && rm -rf /var/lib/apt/lists/*

# Switch back to testuser
USER testuser

# Override command for development
CMD ["bash"]

# CI stage (optimized for CI/CD)
FROM production as ci

# Copy CI-specific configuration
COPY .ci/ .ci/

# Set CI-specific environment variables
ENV CI=true \
    HEADLESS=true \
    NO_SANDBOX=true \
    DISABLE_DEV_SHM=true

# CI-specific command
CMD ["pytest", "-n", "auto", "--alluredir=reports/allure-results", "--junitxml=reports/junit.xml"]

# Advanced Report Generator stage
FROM production as report-generator

# Switch back to root for additional installations
USER root

# Install Node.js for Allure
RUN curl -fsSL https://deb.nodesource.com/setup_18.x | bash - && \
    apt-get install -y nodejs

# Install Allure
RUN apt-get update && apt-get install -y --no-install-recommends \
    openjdk-11-jre-headless \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Download and install Allure
RUN wget -O allure.zip https://github.com/allure-framework/allure2/releases/download/2.24.1/allure-2.24.1.zip && \
    unzip allure.zip -d /opt/ && \
    ln -s /opt/allure-2.24.1/bin/allure /usr/local/bin/allure && \
    rm allure.zip

# Copy advanced reporting utilities
COPY src/utils/advanced_reporting.py /app/src/utils/
COPY config/config.yaml /app/config/

# Switch back to testuser
USER testuser

WORKDIR /app

# Default command to generate and serve advanced reports
CMD ["python", "-c", "from src.utils.advanced_reporting import AdvancedReportingManager; rm = AdvancedReportingManager(); rm.generate_dashboard(); import subprocess; subprocess.run(['streamlit', 'run', '--server.port=8501', '--server.address=0.0.0.0', 'dashboard_app.py'])"]

# Playwright Grid Node stage
FROM production as playwright-grid-node

# Install additional tools for grid execution
USER root
RUN apt-get update && apt-get install -y --no-install-recommends \
    supervisor \
    && rm -rf /var/lib/apt/lists/*

# Configure supervisor for grid node
RUN echo '[supervisord]' > /etc/supervisor/conf.d/supervisord.conf && \
    echo 'nodaemon=true' >> /etc/supervisor/conf.d/supervisord.conf && \
    echo '' >> /etc/supervisor/conf.d/supervisord.conf && \
    echo '[program:playwright-tests]' >> /etc/supervisor/conf.d/supervisord.conf && \
    echo 'command=pytest --alluredir=reports/allure-results -n auto' >> /etc/supervisor/conf.d/supervisord.conf && \
    echo 'directory=/app' >> /etc/supervisor/conf.d/supervisord.conf && \
    echo 'user=testuser' >> /etc/supervisor/conf.d/supervisord.conf && \
    echo 'autostart=false' >> /etc/supervisor/conf.d/supervisord.conf && \
    echo 'autorestart=true' >> /etc/supervisor/conf.d/supervisord.conf

# Switch back to testuser
USER testuser

# Grid node configuration
ENV NODE_MAX_INSTANCES=2 \
    NODE_MAX_SESSION=2 \
    PLAYWRIGHT_GRID_MODE=true

# Command for grid node
CMD ["/usr/bin/supervisord"]

# Dashboard Service stage
FROM production as dashboard-service

# Copy dashboard application
COPY dashboard_app.py /app/
COPY src/utils/advanced_reporting.py /app/src/utils/

# Expose Streamlit port
EXPOSE 8501

# Command to run dashboard
CMD ["streamlit", "run", "dashboard_app.py", "--server.port=8501", "--server.address=0.0.0.0"]