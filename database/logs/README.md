# Application Logs Directory

This directory stores application log files with automatic rotation and retention.

## Log Files

- `app.log` - All application logs (DEBUG/INFO level)
- `error.log` - Errors and exceptions only (ERROR/CRITICAL level)
- `access.log` - HTTP access logs (INFO level)

## Rotation Policy

- **Max file size**: 50MB per log file
- **Retention**: 7 backup files (approximately 7 days)
- **Naming**: Rotated files are named `app.log.1`, `app.log.2`, etc.
- **Auto-cleanup**: Oldest files are automatically deleted when backup count is exceeded

## Log Format

```
[YYYY-MM-DD HH:MM:SS] LEVEL [module:line] message
```

Example:
```
[2026-02-16 10:30:45] INFO [uvicorn.access:324] 127.0.0.1:54321 - "GET /api/v1/sensors HTTP/1.1" 200
```

## Configuration

Log settings are configured in `backend/app/core/config.py`:
- `LOG_LEVEL` - Minimum log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- `LOG_DIR` - Log directory path
- `LOG_MAX_BYTES` - Maximum file size before rotation
- `LOG_BACKUP_COUNT` - Number of backup files to keep

## Development

Logs are mounted from Docker container `/app/logs` to host `./database/logs/`.

View logs in real-time:
```bash
tail -f database/logs/app.log
tail -f database/logs/error.log
```
