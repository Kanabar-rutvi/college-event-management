from django.urls import path
from eventapp import views

urlpatterns = [
    path('', views.index, name='index'),
    path('explore-colleges/', views.explore_colleges, name='explore_colleges'),
    path('college/<int:college_id>/events/', views.college_events, name='college_events'),
    path('event/<int:event_id>/', views.event_detail, name='event_detail'),

    # public auth
    path("login/",   views.login_view,    name="login"),
    path("register/",views.register_view, name="register"),
    path("logout/",  views.logout_view,   name="logout"),

    # user dashboard
    path("dashboard/",        views.dashboard,       name="dashboard"),
    path("register_event/<int:event_id>/", views.register_event, name="register_event"),
    path("user_register_event/<int:event_id>/", views.user_register_event, name="user_register_event"),

    # custom admin
    path("admin/login/",        views.admin_login,     name="admin_login"),
    path("admin/logout/",       views.admin_logout,    name="admin_logout"),
    path("admin/dashboard/",    views.admin_dashboard, name="admin_dashboard"),
    path("admin/edit_college/<int:college_id>/",  views.edit_college,   name="edit_college"),
    path("admin/delete_college/<int:college_id>/",views.delete_college, name="delete_college"),
    path('college/<int:college_id>/add_event/', views.add_event, name='add_event'),
    path("admin/edit_event/<int:event_id>/",   views.edit_event,   name="edit_event"),
    path("admin/delete_event/<int:event_id>/", views.delete_event, name="delete_event"),
]
