from django.db import models
from django.contrib.auth.models import User

class Account(models.Model):
    # This should not really be used at all because of Flaw 4, but for demonstration purposes and convenience's sake it is left on
    username = models.CharField(max_length=50)
    password = models.CharField(max_length=50)

    def __str__(self):
        return self.username

class SaferAccount(models.Model):
    # Fix to Flaw 4: Cryptographic Failures
	username = models.CharField(max_length=50)
	password = models.CharField(max_length=500)

	def __str__(self):
		return self.username
