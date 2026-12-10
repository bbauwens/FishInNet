from django.urls import path
from . import views



urlpatterns = [
    path('', views.home, name='home'),
    path('angler_posts/', views.angler_posts, name='angler_posts'),
    path('conservation_efforts/', views.conservation_info, name='conservation_info'),
    path('signup/', views.signup, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('create_post/', views.create_post, name='create_post'),
    path('edit_post/<int:post_id>/', views.edit_post, name='edit_post'),
    path('delete_post/<int:post_id>/', views.delete_post, name='delete_post'),
    path('comment_post/<int:post_id>/', views.comment_post, name='comment_post'),
    path('edit_comment/<int:comment_id>/', views.edit_comment, name='edit_comment'),
    path('delete_comment/<int:comment_id>/', views.delete_comment, name='delete_comment'),
    path('like_post/<int:post_id>/', views.like_post, name='like_post'),
    path('conservation_post/', views.conservation_post, name='conservation_post'),
    path('conservation_post/<int:event_id>/edit/', views.edit_conservation_post, name='edit_conservation_post'),
    path('conservation_post/<int:event_id>/delete/', views.delete_conservation_post, name='delete_conservation_post'),
    path('manage_accounts/', views.manage_accounts, name='manage_accounts'),  
    path('toggle_user_status/<int:user_id>/', views.toggle_user_status, name='toggle_user_status'),
    path('delete_account/<int:user_id>/', views.delete_account, name='delete_account'),
    path('api/angler_posts/', views.AnglerPostListView.as_view(), name='api_angler_posts'),
    path('api/conservation_info/', views.ConservationInfoListView.as_view(), name='api_conservation_info'),
    path('report_post/<int:post_id>/', views.report_post, name='report_post'),

]