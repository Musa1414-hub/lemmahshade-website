import os

# Worker configuration
workers = int(os.environ.get("GUNICORN_WORKERS", "2"))
worker_class = "sync"
worker_connections = 1000
timeout = 120
keepalive = 5
max_requests = 1000
max_requests_jitter = 100

# Logging
accesslog = "-"
errorlog = "-"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s"'

# Security
limit_request_fields = 100
limit_request_field_size = 8190
limit_request_line = 4094

# Bind
bind = f"0.0.0.0:{os.environ.get('PORT', '5001')}"

# Preload app for better memory usage
preload_app = True

# Graceful shutdown
graceful_timeout = 30

# Worker temp directory (for performance)
worker_tmp_dir = "/dev/shm" if os.path.exists("/dev/shm") else None