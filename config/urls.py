"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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

from planner import views

urlpatterns = [
    path("admin/", admin.site.urls),

    path("api/users/", views.list_users),
    path("api/users/create/", views.create_user),
    path("api/users/describe/", views.describe_user),
    path("api/users/update/", views.update_user),
    path("api/users/teams/", views.get_user_teams),

    path("api/teams/", views.list_teams),
    path("api/teams/create/", views.create_team),
    path("api/teams/describe/", views.describe_team),
    path("api/teams/update/", views.update_team),
    path("api/teams/add-users/", views.add_users_to_team),
    path("api/teams/remove-users/", views.remove_users_from_team),
    path("api/teams/users/", views.list_team_users),

    path("api/boards/create/", views.create_board),
    path("api/boards/close/", views.close_board),
    path("api/boards/list/", views.list_boards),
    path("api/boards/export/", views.export_board),
    path("api/tasks/create/", views.add_task),
    path("api/tasks/status/", views.update_task_status),
]

