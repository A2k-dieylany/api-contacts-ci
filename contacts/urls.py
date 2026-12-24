from rest_framework.routers import DefaultRouter

from .views import ContactViewSet

# trailing_slash=False : /contacts et /contacts/{id}, sans slash final, comme dans le ticket
router = DefaultRouter(trailing_slash=False)
router.register("contacts", ContactViewSet, basename="contact")

urlpatterns = router.urls