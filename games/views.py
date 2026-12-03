from django.db.models import Prefetch
from rest_framework import generics, mixins, viewsets
from rest_framework.permissions import DjangoModelPermissionsOrAnonReadOnly

from .models import Game, Platform
from .serializers import GameSerializer


class GameViewSet(viewsets.ModelViewSet):
    queryset = Game.objects.all().order_by("id")
    serializer_class = GameSerializer
    permission_classes = [DjangoModelPermissionsOrAnonReadOnly]


class DeveloperGameViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = GameSerializer

    def get_queryset(self):
        return Game.objects.filter(developer_id=self.kwargs["developer_pk"]).select_related(
            "developer"
        ).prefetch_related(
            Prefetch("platforms", queryset=Platform.objects.order_by("name"))
        )


class PlatformGameListView(mixins.ListModelMixin, generics.GenericAPIView):
    serializer_class = GameSerializer

    def get_queryset(self):
        return Game.objects.filter(platforms__id=self.kwargs["platform_pk"]).select_related(
            "developer"
        ).prefetch_related(
            Prefetch("platforms", queryset=Platform.objects.order_by("name"))
        ).distinct()

    def get(self, request, *args, **kwargs):
        return self.list(request, *args, **kwargs)


from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, extend_schema_view
from .models import Note
from .serializers import NoteSerializer


@extend_schema_view(
    list=extend_schema(tags=["Заметки"], summary="Список моих заметок", description="Возвращает только заметки текущего пользователя."),
    create=extend_schema(tags=["Заметки"], summary="Создать заметку к игре"),
    retrieve=extend_schema(tags=["Заметки"], summary="Открыть мою заметку", description="Чужая заметка возвращает 404."),
    update=extend_schema(tags=["Заметки"], summary="Изменить заметку"),
    partial_update=extend_schema(tags=["Заметки"], summary="Частично изменить заметку"),
    destroy=extend_schema(tags=["Заметки"], summary="Удалить заметку"),
)
class NoteViewSet(viewsets.ModelViewSet):
    serializer_class = NoteSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Note.objects.none()
        return Note.objects.filter(owner=self.request.user).select_related("game", "owner")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
