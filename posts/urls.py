from rest_framework.routers import DefaultRouter
from .views import TagViewSet, PostViewSet, CommentViewSet

router = DefaultRouter()
router.register(r'tags', TagViewSet, basename="tags")
router.register(r"posts", PostViewSet, basename="posts")
router.register(r"comments", CommentViewSet, basename="comments")

urlpatterns = router.urls
