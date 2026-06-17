from django.urls import path
from . import views

app_name = 'portfolio'

urlpatterns = [
    # Home page - main portal
    path('', views.index, name='index'),
    
    # Schooling page - educational journey
    path('schooling/', views.schooling, name='schooling'),
    
    # College page - college progression
    path('college/', views.college, name='college'),
    
    # About Me page - professional profile
    path('about/', views.aboutme, name='aboutme'),
    path('resumemaker/', views.resume_maker, name='resumemaker'),
    path('calculator/', views.calculator, name='calculator'),
    path('navbar/', views.navbar, name='navbar'),
    path('projects/', views.projects, name='projects'),
    path('docintel/', views.doc_intel, name='doc_intel'),
    path('wealthplanner/', views.indian_wealth_planner, name='wealth_planner'),
]

