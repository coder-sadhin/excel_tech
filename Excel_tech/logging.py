# PYTHON IMPORTS
import os
# PROJECT IMPORTS
from Excel_tech.local_settings import LOGS_DIR


LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{asctime} [{levelname}] {name} {module}.{funcName}:{lineno} '
                      'PID:{process:d} TID:{thread:d} - {message}',
            'style': '{',
            'datefmt': '%Y-%m-%d %H:%M:%S',
        },
        'simple': {
            'format': '{asctime} [{levelname}] {name} - {message}',
            'style': '{',
            'datefmt': '%Y-%m-%d %H:%M:%S',
        },
        'json': {
            'format': '{{"timestamp": "{asctime}", "level": "{levelname}", '
                      '"logger": "{name}", "module": "{module}", '
                      '"function": "{funcName}", "line": {lineno}, '
                      '"process": {process}, "thread": {thread}, '
                      '"message": "{message}"}}',
            'style': '{',
            'datefmt': '%Y-%m-%d %H:%M:%S',
        },
    },  # formatters
    'filters': {
        'require_debug_false': {
            '()': 'django.utils.log.RequireDebugFalse',
        },
        'require_debug_true': {
            '()': 'django.utils.log.RequireDebugTrue',
        },
    },  # filters
    'handlers': {
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
            'filters': ['require_debug_true'],
        },
        'console_production': {
            'level': 'WARNING',
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
            'filters': ['require_debug_false'],
        },
        'file_debug': {
            'level': 'DEBUG',
            'formatter': 'verbose',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': os.path.join(LOGS_DIR, "debug.log"),
            'maxBytes': 10 * 1024 * 1024,  # 10 MB
            'backupCount': 10,
            'encoding': 'utf-8',
        },
        'file_info': {
            'level': 'INFO',
            'formatter': 'verbose',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': os.path.join(LOGS_DIR, "info.log"),
            'maxBytes': 20 * 1024 * 1024,  # 20 MB
            'backupCount': 15,
            'encoding': 'utf-8',
        },
        'file_warnings': {
            'level': 'WARNING',
            'formatter': 'verbose',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': os.path.join(LOGS_DIR, "warnings.log"),
            'maxBytes': 10 * 1024 * 1024,  # 10 MB
            'backupCount': 10,
            'encoding': 'utf-8',
        },
        'file_errors': {
            'level': 'ERROR',
            'formatter': 'verbose',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': os.path.join(LOGS_DIR, "errors.log"),
            'maxBytes': 10 * 1024 * 1024,  # 10 MB
            'backupCount': 20,
            'encoding': 'utf-8',
        },
        'mail_admins': {
            'level': 'ERROR',
            'class': 'Excel_tech.log_filters.ThrottledAdminEmailHandler',
            'filters': ['require_debug_false'],
            'formatter': 'verbose',
        },
    },  # handlers
    'loggers': {
        '': {  # root logger
            'handlers': ['console', 'console_production', 'file_info', 'file_warnings', 'file_errors'],
            'level': os.getenv('DJANGO_LOG_LEVEL', 'INFO').upper(),
        },
        'django': {
            'handlers': ['console', 'file_warnings', 'file_errors', 'mail_admins'],
            'level': 'INFO',
            'propagate': False,
        },
        'django.request': {
            'handlers': ['file_errors', 'mail_admins'],
            'level': 'ERROR',
            'propagate': False,
        },
        'django.security': {
            'handlers': ['file_errors', 'mail_admins'],
            'level': 'ERROR',
            'propagate': False,
        },
        'django.db.backends': {
            'handlers': ['file_debug'],
            'level': 'DEBUG',
            'propagate': False,
        },
        'customauth': {
            'handlers': ['console', 'file_debug', 'file_info'],
            'level': os.getenv('DJANGO_LOG_LEVEL', 'DEBUG').upper(),
            'propagate': False,
        },
        'dashboard': {
            'handlers': ['console', 'file_debug', 'file_info', 'file_warnings'],
            'level': os.getenv('DJANGO_LOG_LEVEL', 'DEBUG').upper(),
            'propagate': False,
        },
        'products': {
            'handlers': ['console', 'file_debug', 'file_info'],
            'level': os.getenv('DJANGO_LOG_LEVEL', 'DEBUG').upper(),
            'propagate': False,
        },
        'orders': {
            'handlers': ['console', 'file_debug', 'file_info', 'file_warnings'],
            'level': os.getenv('DJANGO_LOG_LEVEL', 'DEBUG').upper(),
            'propagate': False,
        },
        'cart': {
            'handlers': ['console', 'file_debug', 'file_info'],
            'level': os.getenv('DJANGO_LOG_LEVEL', 'DEBUG').upper(),
            'propagate': False,
        },
        'wallet': {
            'handlers': ['console', 'file_debug', 'file_info', 'file_warnings'],
            'level': os.getenv('DJANGO_LOG_LEVEL', 'DEBUG').upper(),
            'propagate': False,
        },
        'accessories': {
            'handlers': ['console', 'file_debug', 'file_info'],
            'level': os.getenv('DJANGO_LOG_LEVEL', 'DEBUG').upper(),
            'propagate': False,
        },
        # Performance monitoring
        'performance': {
            'handlers': ['file_info'],
            'level': 'INFO',
            'propagate': False,
        },
        # Security monitoring
        'security': {
            'handlers': ['file_warnings', 'file_errors', 'mail_admins'],
            'level': 'WARNING',
            'propagate': False,
        },
    },  # loggers
}  # logging