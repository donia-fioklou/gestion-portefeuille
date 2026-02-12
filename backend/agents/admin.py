from django.contrib import admin
from .models import Agent


@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = ['matricule', 'get_full_name', 'telephone', 'is_superagent', 'est_actif', 'date_creation']
    list_filter = ['is_superagent', 'est_actif', 'date_creation']
    search_fields = ['matricule', 'user__username', 'user__first_name', 'user__last_name', 'user__email', 'telephone']
    readonly_fields = ['date_creation', 'date_modification']
    
    fieldsets = (
        ('Informations utilisateur', {
            'fields': ('user',)
        }),
        ('Informations agent', {
            'fields': ('matricule', 'telephone', 'is_superagent', 'est_actif')
        }),
        ('Dates', {
            'fields': ('date_creation', 'date_modification'),
            'classes': ('collapse',)
        }),
    )
    
    def get_full_name(self, obj):
        return obj.user.get_full_name() or obj.user.username
    get_full_name.short_description = 'Nom complet'
