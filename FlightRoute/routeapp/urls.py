from django.urls import path
from .views import *

urlpatterns = [
    path('check/', CheckFunc.as_view(), name='check_fun'),
    path('', homepage.as_view(), name='homepage'),
    path('airports/', AirportManage.as_view(), name='airport'),
    path('add_routes/', add_route.as_view(), name='add_route'),
    path('nth-node/',NthNodeView.as_view(), name='nth_nodes'),
    path('longest/', LongestPathView.as_view(), name='longest_node'),
    path('shortest/', ShortestPathView.as_view(), name='shortest_node'),





]