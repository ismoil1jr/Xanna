from django.db import models

# Create your models here.

class Order(models.Model):
    """Represents an order placed by a customer."""
    customer_name = models.CharField(max_length=100)
    address = models.TextField()
    total_cost = models.IntegerField()
    payment_method = models.CharField(max_length=50)
    is_paid = models.BooleanField(default=False)

    def __str__(self):
        return f"Order {self.id} by {self.customer_name}"

