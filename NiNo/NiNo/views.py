from django.contrib.auth import get_user_model, authenticate, login
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from rest_framework import viewsets, filters, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend

from .models import (
    Group,
    Subject,
    TeacherProfile,
    StaffContact,
    Lesson,
    Homework,
)
from .serializers import (
    GroupSerializer,
    SubjectSerializer,
    TeacherProfileSerializer,
    StaffContactSerializer,
    LessonSerializer,
    HomeworkSerializer,
)
from .permissions import IsTeacherOrAdminForHomework


class GroupViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Список учебных групп (только чтение).
    """
    queryset = Group.objects.all().order_by("name")
    serializer_class = GroupSerializer
    permission_classes = [AllowAny]


class SubjectViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Список предметов (только чтение).
    """
    queryset = Subject.objects.all().order_by("name")
    serializer_class = SubjectSerializer
    permission_classes = [AllowAny]


class StaffContactViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Список сотрудников и контактных почт (только чтение).
    """
    queryset = StaffContact.objects.all().order_by("full_name")
    serializer_class = StaffContactSerializer
    permission_classes = [AllowAny]
    filter_backends = [filters.SearchFilter]
    search_fields = ["full_name", "position", "department"]


class LessonViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Расписание занятий (только чтение).
    Поддерживает фильтрацию по группе и дате.
    """
    queryset = Lesson.objects.select_related(
        "group", "subject", "teacher"
    ).all()
    serializer_class = LessonSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["group", "date"]  # /api/lessons/?group=1&date=2025-10-29


class HomeworkViewSet(viewsets.ModelViewSet):
    """
    Домашние задания:
    - чтение доступно всем
    - изменение/создание только для авторизованных (препод/админ)
    """
    queryset = Homework.objects.select_related(
        "group", "subject", "teacher"
    ).all()
    serializer_class = HomeworkSerializer
    permission_classes = [IsTeacherOrAdminForHomework]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["group", "subject", "due_date"]
    ordering_fields = ["due_date", "created_at"]
    ordering = ["-created_at"]

    def perform_create(self, serializer):
        """
        При создании задания автоматически подставим teacher,
        если он есть у текущего пользователя.
        """
        user = self.request.user
        teacher_profile = getattr(user, "teacher_profile", None)
        serializer.save(teacher=teacher_profile)


@method_decorator(csrf_exempt, name="dispatch")
class RegisterView(APIView):
    """
    Простейшая регистрация "ученика":
    - создаёт пользователя Django без прав (не staff, не superuser)
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        User = get_user_model()
        username = request.data.get("username")
        password = request.data.get("password")
        email = request.data.get("email", "")

        if not username or not password:
            return Response(
                {"detail": "username и password обязательны"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if User.objects.filter(username=username).exists():
            return Response(
                {"detail": "Пользователь с таким логином уже существует"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = User.objects.create_user(username=username, email=email, password=password)
        return Response({"detail": "Пользователь создан", "username": user.username})


@method_decorator(csrf_exempt, name="dispatch")
class LoginView(APIView):
    """
    Простой вход через сессию Django.
    SPA (React) работает через прокси Vite, поэтому cookie-сессия подойдёт.
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        user = authenticate(request, username=username, password=password)
        if user is None:
            return Response(
                {"detail": "Неверный логин или пароль"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        login(request, user)
        role = "student"
        if user.is_staff:
            role = "teacher"
        if user.is_superuser:
            role = "admin"

        return Response(
            {
                "detail": "ok",
                "username": user.username,
                "role": role,
            }
        )
