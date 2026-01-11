"""
Custom Admin Site Configuration
"""
from django.contrib import admin
from django.contrib.admin import AdminSite
from django.conf import settings


class GSmartSolutionsAdminSite(AdminSite):
    site_header = settings.ADMIN_SITE_HEADER
    site_title = settings.ADMIN_SITE_TITLE
    index_title = settings.ADMIN_SITE_INDEX_TITLE


# Erstelle custom admin site instance
admin_site = GSmartSolutionsAdminSite(name='admin')
