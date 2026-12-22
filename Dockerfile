FROM python:3.11-slim-bookworm

# From 2001 lab sessions - 3.9-bullseye build didn't work, outdated?
# This worked in lab. Copied from lab.

# Install Microsoft SQL Server requirements
ENV ACCEPT_EULA=Y
RUN apt-get update \
  && apt-get install -y --no-install-recommends curl gcc g++ gnupg unixodbc unixodbc-dev odbcinst

# Add SQL Server ODBC Driver 18 for Debian 12
RUN curl -fsSLo packages-microsoft-prod.deb https://packages.microsoft.com/config/debian/12/packages-microsoft-prod.deb \
  && dpkg -i packages-microsoft-prod.deb \
  && rm packages-microsoft-prod.deb \
  && apt-get update \
  && ACCEPT_EULA=Y apt-get install -y --no-install-recommends msodbcsql18

# Set working directory
WORKDIR /app

# Copy all files to /app directory
COPY . .

# Upgrade pip and install requirements
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# Clean up to reduce image size
RUN apt-get -y clean

# Expose port 8000
EXPOSE 8000

# Run the application
CMD ["python", "app.py"]