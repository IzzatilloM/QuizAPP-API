from django.contrib import admin
from django.urls import path, include


from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi



schema_view = get_schema_view(
   openapi.Info(
      title="Quiz API",
      default_version='v1',
      description="Learn for DRF",
      terms_of_service="https://www.google.com/policies/terms/",
      contact=openapi.Contact(email="musayevizzatillo1@gmail.com"),
      license=openapi.License(name="Codial License"),
   ),
   public=True,
   permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('auth/', include('users.urls')),
    path('', include('quiz.urls')),

]
