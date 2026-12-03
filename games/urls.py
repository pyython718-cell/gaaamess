from django.urls import include, path
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register("games", views.GameViewSet, basename="game")
router.register("notes", views.NoteViewSet, basename="note")
router.register(
    r"developers/(?P<developer_pk>\d+)/games",
    views.DeveloperGameViewSet,
    basename="developer-games",
)

urlpatterns = [
    path("platforms/<int:platform_pk>/games/", views.PlatformGameListView.as_view(), name="platform-games"),
    path("", include(router.urls)),
]
