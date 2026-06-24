from django.db import models

class User(models.Model):
    id = models.AutoField(primary_key=True)

    ACCOUNT_TYPES = [
        ('checking', 'Checking Account'),
        ('savings', 'Savings Account'),
        ('business', 'Business Account'),
    ]
    username=models.CharField(max_length=150,default="")
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    account_type = models.CharField(max_length=20, choices=ACCOUNT_TYPES)
    password = models.CharField(max_length=255)
    dob = models.DateField()
    is_approved = models.BooleanField(default=False)
    is_blocked = models.BooleanField(default=False)
    status = models.CharField(max_length=1000)
    address = models.CharField(max_length=255, blank=True, null=True)
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)


class Transaction(models.Model):
    TRANSACTION_TYPES = (
        ('credit', 'Credit'),
        ('debit', 'Debit'),
        ('transfer', 'Transfer'),
    )

    sender = models.ForeignKey(User, related_name='sent_transactions', on_delete=models.CASCADE) 
    recipient = models.ForeignKey(User, related_name='received_transactions', on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES) 
    note = models.TextField(blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)



class Loan(models.Model):
    LOAN_TYPES = (
        ('personal_loan', 'Personal Loan'),
        ('home_loan', 'Home Loan'),
        ('car_loan', 'Car Loan'),
        ('education_loan', 'Education Loan'),
        ('business_loan', 'Business Loan'),
        ('gold_loan', 'Gold Loan'),
        ('health_loan', 'Health Loan'),
        ('consumer_durable_loan', 'Consumer Durable Loan'),
        ('mortgage_loan', 'Mortgage Loan'),
        ('wedding_loan', 'Wedding Loan'),
    )

    EMPLOYMENT_STATUS_CHOICES = [
        ('employed', 'Employed'),
        ('self-employed', 'Self-Employed'),
        ('unemployed', 'Unemployed'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE) 
    loan_name = models.CharField(max_length=50, choices=LOAN_TYPES) 
    loan_amount = models.DecimalField(max_digits=15, decimal_places=2) 
    loan_term = models.PositiveIntegerField() 
    emi_amount = models.DecimalField(max_digits=15, decimal_places=2)
    interest_amount = models.DecimalField(max_digits=15, decimal_places=2) 
    total_payable = models.DecimalField(max_digits=15, decimal_places=2) 
    remaining_balance = models.DecimalField(max_digits=15, decimal_places=2, default=0.00)  # Add this field
    emi_paid_count = models.IntegerField(default=0)  # Add this field to track number of EMIs paid
    account_type = models.CharField(max_length=20) 
    loan_purpose = models.TextField()
    monthly_income = models.DecimalField(max_digits=15, decimal_places=2)  
    employment_status = models.CharField(max_length=15, choices=EMPLOYMENT_STATUS_CHOICES)
    is_approved = models.BooleanField(default=False)
    is_blocked = models.BooleanField(default=False)
    status = models.CharField(max_length=1000)



class Payment(models.Model):
    PAYMENT_METHODS = (
        ('credit_balance', 'Credit Balance'),
        ('debit_card', 'Debit Card'),
        ('upi', 'UPI'),
    )

    PAYMENT_STATUS = (
        ('PENDING', 'Pending'),
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
    )

    loan = models.ForeignKey(Loan, on_delete=models.CASCADE, related_name='payments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    emi_amount = models.DecimalField(max_digits=15, decimal_places=2)
    payment_method = models.CharField(max_length=14, choices=PAYMENT_METHODS) 
    upi_details = models.CharField(max_length=100, blank=True, null=True)  
    card_details = models.CharField(max_length=16, blank=True, null=True) 
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='PENDING')
    id = models.AutoField(primary_key=True)
    created_at = models.DateTimeField(auto_now_add=True)
    