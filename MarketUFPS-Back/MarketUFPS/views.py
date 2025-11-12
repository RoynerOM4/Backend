from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from django.conf import settings
from rest_framework import status
from .models import Usuario

class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        correo = request.data.get("correo")
        password = request.data.get("password")

        if not correo:
            return Response({"error": "El correo es obligatorio."}, status=400)
        if not password:
            return Response({"error": "La contraseña es obligatoria."}, status=400)

        user = authenticate(request, username=correo, password=password)
        if user is not None:
            refresh = RefreshToken.for_user(user)
            return Response({
                "message": "Inicio de sesión exitoso",
                "access_token": str(refresh.access_token),
                "refresh_token": str(refresh),
                "usuario": {
                    "correo": user.correo,
                    "rol": user.rol.nombre,
                    "estado": user.estado
                }
            }, status=200)
        return Response({"error": "Credenciales inválidas"}, status=401)



class RecoverPasswordView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        correo = request.data.get('correo') or request.data.get('correo_institucional')
        if not correo:
            return Response({"error": "Se requiere el correo"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = Usuario.objects.get(correo_institucional=correo)
        except Usuario.DoesNotExist:
            # No revelar si el correo existe
            return Response({"message": "Si el correo existe, se ha enviado un enlace de recuperación"}, status=status.HTTP_200_OK)

        token_generator = PasswordResetTokenGenerator()
        token = token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))

        frontend = getattr(settings, "FRONTEND_URL", "http://localhost:3000")
        reset_path = f"/reset-password/{uid}/{token}/"
        reset_link = frontend.rstrip("/") + reset_path

        subject = "Restablecer contraseña"
        message = f"Hola,\n\nPara restablecer tu contraseña, abre el siguiente enlace:\n{reset_link}\n\nSi no solicitaste esto, ignora este correo."
        from_email = getattr(settings, "DEFAULT_FROM_EMAIL", settings.EMAIL_HOST_USER if hasattr(settings, "EMAIL_HOST_USER") else None)

        try:
            send_mail(subject, message, from_email, [user.correo_institucional], fail_silently=False)
        except Exception:
            # Falló el envío, pero no exponer detalles al cliente
            return Response({"error": "No se pudo enviar el correo de recuperación"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        return Response({"message": "Si el correo existe, se ha enviado un enlace de recuperación"}, status=status.HTTP_200_OK)


class ResetPasswordConfirmView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        uidb64 = request.data.get("uid")
        token = request.data.get("token")
        new_password = request.data.get("new_password")

        if not uidb64 or not token or not new_password:
            return Response({"error": "uid, token y new_password son requeridos"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = Usuario.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, Usuario.DoesNotExist):
            return Response({"error": "Enlace inválido"}, status=status.HTTP_400_BAD_REQUEST)

        token_generator = PasswordResetTokenGenerator()
        if not token_generator.check_token(user, token):
            return Response({"error": "Token inválido o expirado"}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(new_password)
        user.save()
        return Response({"message": "Contraseña restablecida correctamente"}, status=status.HTTP_200_OK)
