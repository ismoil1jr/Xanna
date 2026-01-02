from payme.views import PaymeWebHookAPIView
 
class PaymeCallBackAPIView(PaymeWebHookAPIView):

    """
    A view to handle Payme webhook API calls.
    This view will handle all the Payme Webhook API events.
    """

    def handle_created_payment(self, params, result, *args, **kwargs):
        """
        Handle the created payment. You can override this method
        """
        print("handle_created_payment",result)


    def handle_successfully_payment(self, params, result, *args, **kwargs):
        """
        Handle the successful payment. You can override this method
        """
        print("handle_successfully_payment",result)

    def handle_cancelled_payment(self, params, result, *args, **kwargs):
        """
        Handle the cancelled payment. You can override this method
        """
        print("handle_cancelled_payment",result)



