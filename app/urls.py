from django.urls import path
from .import views

urlpatterns=[
    path('',views.main,name='main_home'),
    path('admin_login/',views.admin_login,name='admin_login'),
    path('user_login/',views.user_login,name='user_login'),
    path('user_register/',views.user_register,name='user_register'),
    path('admin_dashboard/',views.admin_dashboard,name='admin_dashboard'),
    path('user_dashboard/',views.user_dashboard,name='user_dashboard'),
    path('manage_user/', views.manage_user, name='manage_user'),
    path('approve_user/', views.approve_user, name='approve_user'),
    path('block_user/', views.block_user, name='block_user'),
    path('add_user/', views.add_user, name='add_user'),
    path('view_user/', views.view_user, name='view_user'),
    path('credit_account/', views.credit_account, name='credit_account'),
    path('transfer_amount/', views.transfer_amount, name='transfer_amount'),
    path('bank_statements/', views.bank_statements, name='bank_statements'),
    path('generate_bank_statements_pdf/', views.generate_bank_statements_pdf, name='generate_bank_statements_pdf'),
    path('loan/', views.loan, name='loan'),
    path('approve_loan/', views.approve_loan, name='approve_loan'),
    path('reject_loan/', views.reject_loan, name='reject_loan'),
    path('view_loan/', views.view_loan, name='view_loan'),
    path('view_status/', views.view_status, name='view_status'),
    path('set_pending_loan/', views.set_pending_loan, name='set_pending_loan'),
    path('change_status/', views.change_status, name='change_status'),
    path('payment/<int:loan_id>/', views.payment, name='payment'),
    path('transactions_history/', views.transactions_history, name='transactions_history'),
    path('transaction_history/', views.transaction_history, name='transaction_history'),
    path('check_balance/', views.check_balance, name='check_balance'),
    path('credit_score/',views.credit_score,name='credit_score'),
    path('profile/',views.profile,name='profile'),
    path('logout/', views.logout, name='logout'),







]