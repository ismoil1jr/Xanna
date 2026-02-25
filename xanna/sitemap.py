from django.contrib.sitemaps import Sitemap
from django.urls import reverse


class StaticViewSitemap(Sitemap):
    """Static pages sitemap"""
    priority = 1.0
    changefreq = 'daily'
    
    def items(self):
        return ['home', 'login', 'register']
    
    def location(self, item):
        return reverse(item) if item != 'home' else '/'
