from django.db import models
from django.contrib.auth.models import User #imports Django’s built-in User model, which stores user account data like username, password, email, etc., for authentication and authorization.

class Translation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='translations')
    original_text = models.TextField()
    source_language = models.CharField(max_length=32)
    translated_text = models.TextField()
    target_language = models.CharField(max_length=32)
    created_at = models.DateTimeField(auto_now_add=True)
    input_file = models.FileField(upload_to='uploads/', null=True, blank=True)
        # status, duration, error_message for async operations
    def __str__(self):
        return f'{self.user} {self.source_language}->{self.target_language} {self.created_at}'
