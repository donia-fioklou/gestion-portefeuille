from django.db import models
from django.contrib.auth.models import User


class Agent(models.Model):
    """Modèle représentant un agent bancaire"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='agent_profile')
    matricule = models.CharField(max_length=20, unique=True)
    telephone = models.CharField(max_length=20)
    est_actif = models.BooleanField(default=True)
    is_superagent = models.BooleanField(default=False, verbose_name="Super Agent")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Agent"
        verbose_name_plural = "Agents"
        ordering = ['-date_creation']
        permissions = [
            ("can_create_agents", "Peut créer des agents"),
        ]

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.matricule}"
