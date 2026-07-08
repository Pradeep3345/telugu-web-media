from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'
    verbose_name = 'Core & Utilities'

    def ready(self):
        """Import signals when app starts."""
        import core.signals