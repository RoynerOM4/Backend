from django.urls import path
from .views import LoginView, RecoverPasswordView, ResetPasswordConfirmView

urlpatterns = [
    path('login/', LoginView.as_view(), name='login'),
    
    #RECUPERACION DE CONTRASEÑA
    path("recover-password/", RecoverPasswordView.as_view(), name="recover-password"),
    path("reset-password/", ResetPasswordConfirmView.as_view(), name="reset-password"),


]