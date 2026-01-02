from django.contrib import admin

# Register your models here.
from .models import Order


class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "customer_name",
        "total_cost",
        "payment_method",
        "is_paid"
        )
    list_filter = ("is_paid", "payment_method")
    search_fields = ("customer_name", "address")

    
admin.site.register(Order, OrderAdmin)
