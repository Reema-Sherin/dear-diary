"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from journal import views
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('write/', views.write_entry, name='write_entry'),
    path('entries/', views.diary_entries, name='entries'),
    path('entries/<int:entry_id>/', views.entry_detail, name='entry_detail'),
    path('entries/<int:entry_id>/edit/', views.edit_entry, name='edit_entry'),
    path('entries/<int:entry_id>/delete/', views.delete_entry, name='delete_entry'),
    path('accounts/signup/', views.signup, name='signup'),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('me/', views.achievement_list,name='achievement_list'),
    path('me/add/', views.achievement_create,name='achievement_create'),
    path('me/<int:pk>/delete/', views.achievement_delete, name='achievement_delete'),
    path('me/<int:pk>/edit/',views.achievement_edit,name='achievement_edit'),
    path('todo/', views.todo_list, name='todo_list'),
    path('todo/<int:pk>/complete/', views.todo_complete, name='todo_complete'),
    path('todo/<int:pk>/edit/', views.todo_edit, name='todo_edit'),
    path('todo/<int:pk>/delete/', views.todo_delete, name='todo_delete'),
    path('entry/<int:entry_id>/favourite/', views.toggle_favourite, name='toggle_favourite'),
    path('mood-calendar/', views.mood_calendar, name='mood_calendar'),
    path('privacy/', views.privacy_settings, name='privacy_settings'),
    path('entry/<int:entry_id>/reflect/', views.reflect_on_entry, name='reflect_on_entry'),
    path('ask/', views.ask_diary, name='ask_diary'),
]
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )