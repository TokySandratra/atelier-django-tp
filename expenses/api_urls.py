from rest_framework.routers import DefaultRouter

from .api import ExpenseViewSet

# The router generates /api/expenses/ and /api/expenses/<id>/ from the viewset.
router = DefaultRouter()
router.register("expenses", ExpenseViewSet, basename="expense")
urlpatterns = router.urls
