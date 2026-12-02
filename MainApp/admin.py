from django.contrib import admin

# Register your models here.
from .models import Tournament, Profile, Invite
admin.site.register(Tournament)
admin.site.register(Profile)
admin.site.register(Invite)

# from .models import Division
# admin.site.register(Division)