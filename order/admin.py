from django.contrib import admin

from .models import Order

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """
    Admin interface for Order model.
    """
    list_display = (
        "id",
        "customer_name",
        "total_cost",
        "is_paid"
        )
    list_filter = ("is_paid","payment_method")
    search_fields = ("id","customer_name", "address", "payment_method")

  
