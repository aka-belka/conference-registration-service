from django.urls import path
from . import views

app_name = "events"

urlpatterns = [
    path("", views.events, name="events"),
    path("search_events/", views.search_events, name="search_events"),
    path("statistics/", views.statistics, name="statistics"),
    path("<slug:slug>/", views.event_detail, name="event_detail"),
]
