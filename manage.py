#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys
import warnings

# === Suppress annoying GLib-GIO warnings on Windows ===
if os.name == 'nt':
    os.environ['G_MESSAGES_DEBUG'] = 'none'
    os.environ['GIO_EXTRA_MODULES'] = ''
    os.environ['G_DEBUG'] = 'fatal-criticals'
    
    # Suppress this specific warning
    warnings.filterwarnings("ignore", message=".*UWP app.*supports.*extensions but has no verbs")
    warnings.filterwarnings("ignore", category=UserWarning)

    # Optional: Redirect GLib warnings to null (strongest method)
    if hasattr(os, 'dup2'):
        try:
            devnull = os.open(os.devnull, os.O_WRONLY)
            os.dup2(devnull, sys.stderr.fileno())
        except:
            pass

def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Excel_tech.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
