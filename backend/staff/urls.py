from django.urls import path

from . import views

urlpatterns = [
    path("registrations/<int:registration_id>/placements/<int:placement_no>/transfer", views.placement_transfer),
    path("registrations/<int:registration_id>/placements/<int:placement_no>/cancel", views.placement_cancel),
    path("registrations/<int:registration_id>/placements/<int:placement_no>/check-in", views.placement_check_in),
    path("registrations/<int:registration_id>/placements/<int:placement_no>/check-out", views.placement_check_out),
    path("shelters", views.shelters),
    path("shelters/<int:shelter_id>", views.shelter_detail),
    path("registrations", views.registrations),
    path("registrations/<int:registration_id>", views.registration_detail),
    path("shelters/<int:shelter_id>/placements", views.shelter_placements),
    path("auth/login", views.login),
    path("events", views.events),
    path("events/<int:event_id>", views.event_detail),
    path("notices", views.notices),
    path("notices/<int:notice_id>", views.notice_detail),
]
