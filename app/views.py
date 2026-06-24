from django.shortcuts import render,redirect,get_object_or_404
from .models import *
from django.contrib import admin
from django.contrib import messages
from decimal import Decimal
from django.http import HttpResponse
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from app.logic import *
from django.contrib import messages
from django.db.models import Sum
from django.utils import timezone

def admin_login(request):
    if request.method == "POST":
        username = request.POST.get("username", "")
        password = request.POST.get("password", "")

        if username == "admin" and password == "admin":
            return redirect("admin_dashboard")
        else:
            messages.error(request, "Invalid Login Credentials")  # Add 'request' as the first argument
            return render(request, "admin1/admin_login.html")
        
    return render(request, "admin1/admin_login.html")

def admin_dashboard(request):
    user=request.session.get('user_id')
    total_loans = Loan.objects.filter(user=user).count()
    pending_loans = Loan.objects.filter(status='PENDING').count()
    accepted_loans = Loan.objects.filter(is_approved=True).count() 
    blocked_loans = Loan.objects.filter(is_blocked=True).count() 
    accepted_users = User.objects.filter(is_approved=True).count() 
    blocked_users = User.objects.filter(is_blocked=True).count() 
    pending_users = Loan.objects.filter(status='PENDING').count()
    total_users = User.objects.all().count()
    total_loans = Loan.objects.filter(user=user).count()

    today = timezone.now().date()

    context = {
        'pending_loans': pending_loans,
        'accepted_users': accepted_users,
        'pending_users': blocked_users,
        'accepted_loans':accepted_loans,
        'blocked_loans':blocked_loans,
        'total_users':total_users,
        'pending_users':pending_users,
        'total_loans':total_loans,
        'user':user,


    }

    return render(request, 'admin1/admin_dashboard.html', context)

def main(request):
    return render(request,'main/main_home.html')

def user_register(request):
    if request.method == "POST":
        username = request.POST.get("username", "")
        password = request.POST.get("password", "")
        email = request.POST.get("email", "")
        phone = request.POST.get("phone", "")
        dob = request.POST.get("dob", "")
        address=request.POST.get("address","")
        account_type = request.POST.get("account_type", "")

        print(request.method)
        print(username)

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists. Please try with another email.")
            return redirect('user_login')
        
        user = User(
            username=username,
            password=password, 
            email=email,
            phone=phone,
            dob=dob,
            address=address,
            account_type=account_type,
        )
        user.save()
        messages.success(request, "Account created successfully!")
        return redirect('user_login')
    return render(request, "user/user_login.html")


import decimal

def user_login(request):
    if request.method == "POST":
        username = request.POST.get("username", "")
        password = request.POST.get("password", "")
        user = User.objects.filter(username=username).first()
        if not user:
            return render(request, "user/user_login.html", context={"msg": "invalid login"})

        if user.status != "APPROVED":
            if user.status == "BLOCKED":
                msg = "user is blocked and cannot log in."
            else:
                msg = "user needs to be approved by the admin."
            messages.error(request, msg)
            return redirect('user_login')

        if user.password == password:
            request.session['user_id'] = user.id
            request.session['user_username'] = user.username
            request.session['user_account_type'] = user.account_type
            
            # Convert decimal balance to float
            request.session['user_balance'] = float(user.balance) if isinstance(user.balance, decimal.Decimal) else user.balance
            
            return redirect("user_dashboard")

        else:
            return render(request, "user/user_login.html", context={"msg": "Invalid credentials"})

    return render(request, "user/user_login.html")


def approve_user(request):
    if request.method=="POST":
        user_id = request.POST.get('id')
        user = User.objects.filter(id=int(user_id)).first()
        user.is_approved=True
        user.is_blocked=False
        if user.status == 'APPROVED':
                messages.warning(request, f"User {user.username} is already approved")
        else:
                user.status = 'APPROVED'
                user.save()
                messages.success(request, f"User {user.username} has been approved!")
    return redirect("manage_user")

def block_user(request):
    if request.method=="POST":
        user_id = request.POST.get('id')
        user = User.objects.filter(id=int(user_id)).first()
        user.is_approved=False
        user.is_blocked=True
        if user.status == 'BLOCKED':
            messages.warning(request, f"User {user.username} is already blocked")
        else:
            user.status = 'BLOCKED'
            user.save()
            messages.success(request, f"User {user.username} has been blocked")
    return redirect("manage_user")

def manage_user(request):
    data = User.objects.filter().values(
        "id",
        "username",
        "email",
        "status",
        "is_approved",
        "account_type",
        "is_blocked",
        )
    return render(request, "admin1/manage_user.html" ,context={"data":list(data)})


def user_dashboard(request):
    # Get the logged-in user
    user_id = request.session.get("user_id")
    user = get_object_or_404(User, id=user_id)
    total_loans = Loan.objects.filter(user=user).count()

    user_balance = user.balance

    savings_accounts_count = Loan.objects.filter(user=user, loan_name="savings_loan").count()

    context = {
        'total_loans': total_loans,
        'user_balance': user_balance,
        'savings_accounts_count': savings_accounts_count,
        'user': user
    }

    return render(request, 'user/user_dashboard.html', context)

def add_user(request):
    if request.method == "POST":
        username = request.POST.get("username", "")
        email = request.POST.get("email", "")
        password = request.POST.get("password", "")
        dob = request.POST.get("dob", "")
        address = request.POST.get("address", "")
        account_type=request.POST.get("account_type","")
        phone=request.POST.get("phone","")
        user = User.objects.create(
            username=username,
            email=email,
            password="123456",
            address=address,
            dob=dob,
            account_type=account_type,
            phone=phone,
        )
        request.session['user_id'] = user.id
        request.session['user_username'] = user.username
        request.session['user_email'] = user.email
        request.session['user_dob'] = user.dob
        request.session['user_account_type'] = user.account_type

        messages.success(request, "User added successfully and data stored in session!")
        return redirect("manage_user")
    return render(request, "admin1/add_user.html")

def view_user(request):
    users = User.objects.all()
    return render(request, 'admin1/view_user.html', {'users': users})

def check_balance(request):
    user_id = request.session.get("user_id")
    if user_id:
        user = get_object_or_404(User, id=user_id)
        current_balance = user.balance
        username = user.username  # Get the username
    else:
        current_balance = 0
        username = None

    return render(request, 'user/check_balance.html', {'current_balance': current_balance, 'user_id': user_id, 'username': username})

def credit_account(request):
    user_id = request.session.get("user_id")
    user = User.objects.get(id=user_id)

    if request.method == 'POST':
        amount = Decimal(request.POST.get('amount', 0))
        note = request.POST.get('note', '')

        if amount <= 0:
            messages.error(request, "Amount must be greater than zero!")
            return redirect('credit_account')
        user.balance += amount
        user.save()

        Transaction.objects.create(
            sender=user,
            recipient=user,
            amount=amount,
            note=note,
            transaction_type='Credit'
        )

        messages.success(request, f"₹{amount} credited successfully! Current Balance: ₹{user.balance}")
        return redirect('user_dashboard')

    return render(request, 'user/credit_account.html', {
        'current_balance': user.balance,
        'username': user.username 
    })

from django.db.models import Q 

def bank_statements(request):
    user_id = request.session.get("user_id")
    user = User.objects.get(id=user_id)

    transactions = Transaction.objects.filter(
            Q(sender=user) | Q(recipient=user)
        )
    return render(request, 'user/bank_statements.html', {
        'transactions': transactions,
        'user':user
    })

def transfer_amount(request):
    user_id=request.session.get("user_id")
    sender_username = request.session.get('user_username')
    if not sender_username:
        messages.error(request, "User not logged in!")
        return redirect('login')

    sender = User.objects.get(username=sender_username)

    if request.method == 'POST':
        recipient_username = request.POST.get('recipient')
        amount = Decimal(request.POST.get('amount', '0'))  
        note = request.POST.get('note', '')

        try:
            recipient = User.objects.get(username=recipient_username)
        except User.DoesNotExist:
            messages.error(request, "Recipient not found!")
            return redirect('transfer_amount')

        if amount <= 0:
            messages.error(request, "Amount must be greater than zero!")
            return redirect('transfer_amount')

        if sender.balance < amount:
            messages.error(request, "Insufficient balance!")
            return redirect('transfer_amount')

        sender.balance -= amount
        sender.save()

        recipient.balance += amount
        recipient.save()

        transaction = Transaction(
            sender=sender, 
            recipient=recipient,
            amount=amount,
            note=note,
            transaction_type='transfer'
        )
        transaction.save()
        messages.success(request, f"₹{amount} transferred successfully to {recipient.username}!")
        return redirect('bank_statements')

    return render(request, 'user/transfer_amount.html', {
        'sender': sender,
        'user_id':user_id 
    })

def generate_bank_statements_pdf(request):
    user_id = request.session.get("user_id") 
    user = get_object_or_404(User, id=user_id) 

    transactions = Transaction.objects.filter(sender=user)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="bank_statement_{user.username}.pdf"'
    c = canvas.Canvas(response, pagesize=letter)
    width, height = letter

    c.setFont("Helvetica-Bold", 16)
    c.drawString(200, height - 40, f"Bank Statement for {user.username}")

    c.setFont("Helvetica-Bold", 10)
    c.drawString(30, height - 80, "Date & Time")
    c.drawString(150, height - 80, "Sender")
    c.drawString(230, height - 80, "Receiver")
    c.drawString(310, height - 80, "Type")
    c.drawString(400, height - 80, "Amount (₹)")
    c.drawString(480, height - 80, "Note")
    c.line(30, height - 85, 550, height - 85)

    y_position = height - 100
    for txn in transactions:
        c.setFont("Helvetica", 10)
        c.drawString(30, y_position, txn.timestamp.strftime("%d-%m-%Y %H:%M"))
        
        sender_username = txn.sender.username if txn.sender else "N/A"
        receiver_username = txn.recipient.username if txn.recipient else "N/A"

        c.drawString(150, y_position, sender_username)
        c.drawString(230, y_position, receiver_username)
        
        c.drawString(310, y_position, txn.transaction_type.capitalize())
        c.drawString(400, y_position, str(txn.amount))
        c.drawString(480, y_position, txn.note if txn.note else "-")

        y_position -= 20  
        if y_position <= 50:
            c.showPage()  # Create a new page
            c.setFont("Helvetica-Bold", 10)
            c.drawString(30, height - 40, "Date & Time")
            c.drawString(150, height - 40, "Sender")
            c.drawString(230, height - 40, "Receiver")
            c.drawString(310, height - 40, "Type")
            c.drawString(400, height - 40, "Amount (₹)")
            c.drawString(480, height - 40, "Note")
            c.line(30, height - 45, 550, height - 45)
            y_position = height - 60  # Reset Y position for the next page

    c.showPage()
    c.save()

    return response

def loan(request):
    user_id = request.session.get("user_id")
    user = get_object_or_404(User, id=user_id)
    username = user.username

    if request.method == "POST":
        loan_name = request.POST.get('loan_name')
        loan_amount = Decimal(request.POST.get('loan_amount')) 
        loan_term = int(request.POST.get('loan_term'))  
        account_type = request.POST.get('account_type')
        loan_purpose = request.POST.get('loan_purpose')
        monthly_income = Decimal(request.POST.get('income')) 
        employment_status = request.POST.get('employment_status')
        interest_rate = {
            3: Decimal('0.01'),
            6: Decimal('0.009'),  
            9: Decimal('0.008'),  
            12: Decimal('0.007'), 
            15: Decimal('0.006'), 
            18: Decimal('0.005'), 
            21: Decimal('0.0045'),
        }
        interest_rate_value = interest_rate.get(loan_term)
        if interest_rate_value is None:
            messages.error(request, "Invalid loan term selected!")
            return redirect('loan')
        emi_amount = (loan_amount * interest_rate_value * (1 + interest_rate_value) ** loan_term) / ((1 + interest_rate_value) ** loan_term - 1)
        total_amount_paid = emi_amount * loan_term
        interest_amount = total_amount_paid - loan_amount
        loan_application = Loan(
            user_id=user_id,
            loan_name=loan_name,
            loan_amount=loan_amount,
            loan_term=loan_term,
            emi_amount=round(emi_amount, 2), 
            interest_amount=round(interest_amount, 2), 
            total_payable=round(total_amount_paid, 2), 
            account_type=account_type,
            loan_purpose=loan_purpose,
            monthly_income=monthly_income,
            employment_status=employment_status,
        )
        loan_application.save()
        messages.success(request, "Your loan application has been submitted successfully!")
        return redirect('loan')
    return render(request, 'user/loan.html',{'username':username})

def approve_loan(request):
    if request.method=="POST":
        loan_id = request.POST.get('id')
        loan = Loan.objects.filter(id=int(loan_id)).first()
        loan.is_approved=True
        loan.is_blocked=False
        if loan.status == 'APPROVED':
                messages.warning(request, f"User  {loan.user.username} is already approved")
        else:
                loan.status = 'APPROVED'
                loan.save()
                messages.success(request, f"User {loan.user.username} has been approved!")
    return redirect("change_status")

def reject_loan(request):
    if request.method=="POST":
        loan_id = request.POST.get('id')
        loan = Loan.objects.filter(id=int(loan_id)).first()
        loan.is_approved=False
        loan.is_blocked=True
        if loan.status == 'REJECTED':
            messages.warning(request, f"User {loan.user.username} is already blocked")
        else:
            loan.status = 'REJECTED'
            loan.save()
            messages.success(request, f"User {loan.user.username} has been blocked")
    return redirect("change_status")

def view_loan(request):
    data = Loan.objects.all()

    approved_count = data.filter(status='APPROVED').count()
    pending_count = data.filter(status='PENDING').count()
    rejected_count = data.filter(status='REJECTED').count()

    return render(request, 'admin1/view_loan.html', {
        'data': data,
        'approved_count': approved_count,
        'pending_count': pending_count,
        'rejected_count': rejected_count
    })
def view_status(request):
    user_id = request.session.get("user_id")
    user = get_object_or_404(User, id=user_id)
    
    data = Loan.objects.filter(user=user)
    
    approved_count = data.filter(status='APPROVED').count()
    pending_count = data.filter(status='PENDING').count()
    rejected_count = data.filter(status='REJECTED').count()

    loan_data = []
    total_credit_score = 0 
    loan_count = len(data)

    for loan in data:
        credit_score = calculate_credit_score(loan)
        total_credit_score += credit_score 
        
        loan_data.append({
            'loan': loan,
            'is_loan_paid': loan.total_payable <= 0,
            'credit_score': credit_score,
        })

    if loan_count > 0:
        average_credit_score = total_credit_score / loan_count
    else:
        average_credit_score = 700

    return render(request, 'user/view_status.html', {
        'loan_data': loan_data,
        'user_id': user_id,
        'user': user,
        'approved_count': approved_count,
        'pending_count': pending_count,
        'rejected_count': rejected_count,
        'average_credit_score': average_credit_score 
    })

from decimal import Decimal

def calculate_credit_score(loan):
    score = Decimal(700)
    if loan.emi_paid_count == 0:
        return Decimal(0) 
    if loan.total_payable <= 0:
        score += Decimal(50)
    if loan.loan_term <= 12: 
        score += Decimal(20)
    if loan.remaining_balance < loan.loan_amount * Decimal(0.2):
        score += Decimal(15)
    if loan.emi_paid_count > loan.loan_term / 2:
        score += Decimal(25)
    if loan.status in ['PENDING', 'REJECTED']:
        score -= Decimal(50)
    score = max(Decimal(300), min(score, Decimal(850)))

    return score


def set_pending_loan(request):
    if request.method == "POST":
        loan_id = request.POST.get('id')
        try:
            loan = Loan.objects.get(id=loan_id)
            loan.status = 'PENDING'
            loan.save()
            messages.success(request, f"Loan application {loan_id} set to pending.")
        except Loan.DoesNotExist:
            messages.error(request, "Loan not found.")
    return redirect('change_status')

def change_status(request):
    data = Loan.objects.all()

    approved_count = data.filter(status='APPROVED').count()
    pending_count = data.filter(status='PENDING').count()
    rejected_count = data.filter(status='REJECTED').count()

    return render(request, 'admin1/change_status.html', {
        'data': data,
        'approved_count': approved_count,
        'pending_count': pending_count,
        'rejected_count': rejected_count
    })
import datetime


def payment(request, loan_id):
    loan = get_object_or_404(Loan, id=loan_id)
    user_id = request.session.get("user_id")
    user = get_object_or_404(User, id=user_id)

    if request.method == 'POST':
        emi_amount = Decimal(request.POST.get('emi_amount'))
        payment_method = request.POST.get('payment_method')  
        card_details = request.POST.get('card_details', '')  
        upi_details = request.POST.get('upi_details', '') 
        debit_card = request.POST.get('debit_card', '') 
        is_loan_paid = loan.total_payable <= 0  #

        print(f"Selected payment method: {payment_method}")
        print(f"EMI Amount: {emi_amount}")

        if is_loan_paid:
            messages.error(request, "This loan has already been fully paid off and is closed.")
            return redirect('payment', loan_id=loan.id)
        if payment_method == 'credit_balance':
            if user.balance < emi_amount:
                messages.error(request, "Insufficient balance. Please top up your account.")
                return redirect('payment', loan_id=loan.id)

            user.balance -= emi_amount
            user.save()

            print(f"Before Payment: Total Payable = {loan.total_payable}")
            print(f"Before Payment: Remaining Balance = {loan.remaining_balance}")

            loan.total_payable -= emi_amount
            loan.remaining_balance -= emi_amount 
            loan.emi_paid_count += 1

            if loan.total_payable <= 0:
                loan.loan_term = 0 
                loan.remaining_balance = 0 
                print("Loan is fully paid. Marking as closed.")

            loan.save()

            result = addData({
                "type": "user",
                "user_id": user.id, 
                "user_username": user.username,
                "loan_name": loan.loan_name,
                "emi_amount": float(emi_amount),
                "payment_method": payment_method,
                "card_details": card_details, 
                "upi_details": upi_details, 
                "status": 'Success',
                "created_at": datetime.datetime.now().strftime("%Y-%m-%d %H-%M-%S")
            })

            print(f"Transaction recorded: {result}")

            messages.success(request, 'Your payment has been successfully processed using credit balance and balance updated.')
            return redirect('payment', loan_id=loan.id)

        elif payment_method == 'debit_card':
            print("Processing card payment...")

            if debit_card:
                print(f"Before Payment: Total Payable = {loan.total_payable}")
                print(f"Before Payment: Remaining Balance = {loan.remaining_balance}")

                loan.total_payable -= emi_amount
                loan.remaining_balance -= emi_amount
                loan.emi_paid_count += 1  

                if loan.total_payable <= 0:
                    loan.loan_term = 0 
                    loan.remaining_balance = 0  
                    print("Loan is fully paid. Marking as closed.")

                loan.save()

                result = addData({
                    "user_username": user.username,
                    "user_id": user.id, 
                    "loan_name": loan.loan_name,
                    "emi_amount": float(emi_amount),
                    "payment_method": payment_method,
                    "debit_card": debit_card,
                    "status": 'Success',
                    "created_at": datetime.datetime.now().strftime("%Y-%m-%d %H-%M-%S")
                })

                print(result)
                return redirect('payment', loan_id=loan.id)

            else:
                messages.error(request, 'Please provide card details.')
                return redirect('payment', loan_id=loan.id)

        elif payment_method == 'upi':
            print("Processing UPI payment...")

            if upi_details:
                print(f"Before Payment: Total Payable = {loan.total_payable}")
                print(f"Before Payment: Remaining Balance = {loan.remaining_balance}")

                loan.total_payable -= emi_amount
                loan.remaining_balance -= emi_amount
                loan.emi_paid_count += 1 

                if loan.total_payable <= 0:
                    loan.loan_term = 0
                    loan.remaining_balance = 0 
                    print("Loan is fully paid. Marking as closed.")

                loan.save()

                result = addData({
                    "user_username": user.username,
                    "user_id": user.id, 
                    "loan_name": loan.loan_name,
                    "emi_amount": float(emi_amount),
                    "payment_method": payment_method,
                    "upi_details": upi_details,
                    "status": 'Success',
                    "created_at": datetime.datetime.now().strftime("%Y-%m-%d %H-%M-%S")
                })

                print(result) 

                messages.success(request, 'Your payment has been successfully processed using UPI and balance updated.')
                return redirect('payment', loan_id=loan.id)

            else:
                messages.error(request, 'Please provide UPI details.')
                return redirect('payment', loan_id=loan.id)

        else:
            messages.error(request, "Invalid payment method selected.")
            return redirect('payment', loan_id=loan.id)

    return render(request, 'user/payment.html', {'loan': loan})


def transactions_history(request):
    transactions = retriveData()
    print(transactions)

    success_transactions = [t for t in transactions if t.get('status') == 'Success']
    pending_transactions = [t for t in transactions if t.get('status') == 'Pending']
    failed_transactions = [t for t in transactions if t.get('status') == 'Failed']

    return render(request, 'admin1/transactions_history.html', {
        'transactions': transactions,
        'success_count': len(success_transactions),
        'pending_count': len(pending_transactions),
        'failed_count': len(failed_transactions),
    })


def transaction_history(request):
    user_id = request.session.get("user_id")
    user = get_object_or_404(User, id=user_id)
    
    # Retrieve all transactions (assuming this fetches all transactions)
    transactions = retriveData()  # This should fetch all transactions for all users
    
    # Filter transactions to include only the logged-in user's transactions
    user_transactions = [transaction for transaction in transactions if transaction.get('user_id') == user_id]
    print(f"Filtered transactions for user {user_id}: {user_transactions}")

    if not user_transactions:
        print("No transactions found for this user.")
    
    # Filter transactions by status (Success, Pending, Failed)
    success_transactions = [transaction for transaction in user_transactions if transaction.get('status') == 'Success']
    pending_transactions = [transaction for transaction in user_transactions if transaction.get('status') == 'Pending']
    failed_transactions = [transaction for transaction in user_transactions if transaction.get('status') == 'Failed']

    print(f"Success transactions: {success_transactions}")
    print(f"Pending transactions: {pending_transactions}")
    print(f"Failed transactions: {failed_transactions}")

    # Get counts for each status type
    success_count = len(success_transactions)
    pending_count = len(pending_transactions)
    failed_count = len(failed_transactions)

    print(f"Success count: {success_count}")
    print(f"Pending count: {pending_count}")
    print(f"Failed count: {failed_count}")

    # Render the template with the filtered transactions and other context
    return render(request, 'user/transaction_history.html', {
        'transactions': user_transactions,
        'success_count': success_count,
        'pending_count': pending_count,
        'failed_count': failed_count,
        "user_id": user_id,
        "user": user
    })


def credit_score(request):
    user_id = request.session.get("user_id")
    
    # Debugging: Print user_id from session to check if it's being set correctly
    print(f"User ID from session: {user_id}")

    # Retrieve the user object based on the user_id from the session
    user = get_object_or_404(User, id=user_id)
    
    # Debugging: Print user to verify it's the correct user
    print(f"User object: {user}")

    data = Loan.objects.filter(user=user)

    # Debugging: Print the data to check if it's filtering correctly
    print(f"Loans for user {user_id}: {data}")

    # Create loan_data with loan and is_loan_paid flag
    loan_data = []
    for loan in data:
        credit_score = calculate_credit_score(loan)
        loan_data.append({
            'loan': loan,
            'credit_score': credit_score,
            'is_loan_paid': loan.total_payable <= 0  # Check if the loan is fully paid off
        })

    return render(request, 'user/credit_score.html', {
        'loan_data': loan_data,
        'user_id': user_id,
        'user': user,
    })


def profile(request):
    user_id = request.session.get("user_id")
    user = get_object_or_404(User, id=user_id)
    total_transactions = Transaction.objects.filter(sender=user).count() + Transaction.objects.filter(recipient=user).count()
    loan_applications = Loan.objects.filter(user=user).count()
    return render(request, 'user/profile.html', {
        'user': user,
        'total_transactions': total_transactions,
        'loan_applications': loan_applications,
    })


def logout(request):
    request.session.flush()
    messages.success(request, "You have logged out successfully!")
    return redirect('main_home')