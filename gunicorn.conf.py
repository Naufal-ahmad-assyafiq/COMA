import os

# Server configuration
bind = f"0.0.0.0:{os.getenv('PORT', '10000')}"

# Worker configuration
workers = 1
worker_class = "gthread"
threads = 4

# Request timeout
timeout = 300
graceful_timeout = 30
keepalive = 5

# Logging
accesslog = "-"
errorlog = "-"
loglevel = "info"

# Application configuration
preload_app = False
daemon = False