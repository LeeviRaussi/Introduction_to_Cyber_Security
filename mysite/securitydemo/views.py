from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import redirect
from django.contrib.auth.models import User
from django.db import connection
from .models import Account, SaferAccount
import hashlib
import logging

# Fix to Flaw 5: Security Logging and Monitoring Failures
# Source https://docs.djangoproject.com/en/3.1/topics/logging/#using-logging
""" logger = logging.getLogger(__name__) """

@login_required(login_url="/login/")
def homeView(request):
    return render(request, 'securitydemo/home.html')

#Fix to Flaw 1: Broken Access Control
#@login_required(login_url="/login/")
def membersView(request):
    return render(request, 'securitydemo/members.html')

def registerView(request):
    if request.method == 'POST':
        password = "honey"
        # Fix to Flaw 2: Identification and Authentication Failures
        """ password = request.POST.get('password').strip()
        if len(password) < 12:
            return redirect('/') """
        username = request.POST.get('username').strip()
        if User.objects.filter(username=username).exists():
            # Fix to Flaw 5: Security Logging and Monitoring Failures
            """ logger.error('Someone tried to register already existing user') """
            return render(request, 'securitydemo/register.html')
        else:
            newUser = User.objects.create_user(username, "", password)
            newUser.save()
            # Fix to Flaw 5: Security Logging and Monitoring Failures
            """ logger.error('New user has been registered') """
        return redirect('/')
    return render(request, 'securitydemo/register.html')

@login_required(login_url="/login/")
def addView(request):
    if not request.user.is_superuser:
        return redirect('/')

    if request.method == 'POST':
        user = request.POST.get('username').strip()
        pword = request.POST.get('password').strip()
        newAccount = Account(username=user, password=pword)
        newAccount.save()
        # Fix to Flaw 4: Cryptographic Failures
        # Both the flaw and the fix are enabled for the sake of convenience as they don't exclude each other
        # Source for how hashlib works https://www.geeksforgeeks.org/python/how-to-hash-passwords-in-python/
        hashed = hashlib.sha256(pword.encode())
        newSaferAccount = SaferAccount(username=user, password=hashed)
        newSaferAccount.save()

    return render(request, 'securitydemo/add.html')

@login_required(login_url="/login/")
def searchView(request):
    items = request.session.get('items', [])

    while len(items) > 0:
        items.pop()

    if request.method == 'POST':
        inquiry = request.POST.get('search').strip()
        cursor = connection.cursor()
        # ' UNION SELECT password FROM securitydemo_account -- %' creates easy injection
        sql_inquiry = "SELECT username FROM securitydemo_account WHERE username LIKE '%" + inquiry + "%'"
        # Fix to Flaw 4: Cryptographic Failures
        # ' UNION SELECT password FROM securitydemo_saferaccount -- %' creates easy injection
        """ sql_inquiry = "SELECT username FROM securitydemo_saferaccount WHERE username LIKE '%" + inquiry + "%'" """
        results = cursor.execute(sql_inquiry)
        # This for-loop has to be commented when fixing Flaw 3
        """ for result in results:
            items.append(result[0]) """
        # Fix to Flaw 3: Injection
        # Source for how to use parameters https://forum.djangoproject.com/t/django-using-cursor-execute-for-sql-where-like-querying/1443
        """ san_results = cursor.execute("SELECT username FROM securitydemo_account WHERE username LIKE %s", ["%" + inquiry + "%"])
        for result in san_results:
            items.append(result[0]) """
        # Fix for both Flaws 3 and 4
        san_results = cursor.execute("SELECT username FROM securitydemo_saferaccount WHERE username LIKE %s", ["%" + inquiry + "%"])
        for result in san_results:
            items.append(result[0])

        request.session['items'] = items

    return render(request, 'securitydemo/search.html', {'items' : items})