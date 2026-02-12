from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AgentViewSet, register_agent, login_agent

router = DefaultRouter()
router.register(r'agents', AgentViewSet, basename='agent')

urlpatterns = [
    path('', include(router.urls)),
    path('register/', register_agent, name='agent-register'),
    path('login/', login_agent, name='agent-login'),
]
