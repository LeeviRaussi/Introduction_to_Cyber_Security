from django.contrib import admin

from .models import Account, SaferAccount

admin.site.register(Account)
admin.site.register(SaferAccount)
