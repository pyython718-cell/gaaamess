from django.db.models import Prefetch
from rest_framework import generics, mixins, viewsets

from .models import Game, Platform
from .serializers import GameSerializer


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
