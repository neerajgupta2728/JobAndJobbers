class PayPalPaymentsForm:
    def __init__(self, initial=None, *args, **kwargs):
        self.initial = initial or {}

    def render(self):
        return "<form>paypal</form>"
