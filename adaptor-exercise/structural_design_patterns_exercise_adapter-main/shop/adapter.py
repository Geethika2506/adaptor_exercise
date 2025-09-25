
"""Implement the Adapter(s) so our app can speak to 3rd-party SDKs.

Goal: Make StripeAPI and PayPalClient usable via the PaymentProcessor interface without
changing the app code in app.checkout.
"""
from .payments import PaymentProcessor
from .third_party_providers import StripeAPI, PayPalClient

class StripeAdapter(PaymentProcessor):
    """Adapt StripeAPI(charge amount_cents) -> dict to PaymentProcessor(pay amount_eur) -> str."""
    def __init__(self, client: StripeAPI):
        self.client = client

    def pay(self, amount: float) -> str:
        if not isinstance(amount, (int, float)) or amount <= 0:
            raise ValueError("Amount must be a positive number.")

        # Convert amount from EUR to cents
        amount_cents = int(amount * 100)
        response = self.client.charge(amount_cents)
        if response.get("status") != "success":
            raise RuntimeError("Stripe payment failed.")

        return f"paid {amount:.2f} EUR via Stripe ({response.get('id')})"

class PayPalAdapter(PaymentProcessor):
    """Adapt PayPalClient(make_payment total: float) -> (bool, total) to PaymentProcessor interface."""
    def __init__(self, client: PayPalClient):
        self.client = client

    def pay(self, amount: float) -> str:
        if not isinstance(amount, (int, float)) or amount <= 0:
            raise ValueError("Amount must be a positive number.")
        # - Call self.client.make_payment(amount)
        # - Validate the success flag
        # - Return: "paid 12.34 EUR via PayPal (merchant@example.com)"
        success, total = self.client.make_payment(amount)
        if not success:
            raise RuntimeError("PayPal payment failed.")

        merchant_id = getattr(self.client, "account_email", "unknown")
        return f"paid {total:.2f} EUR via PayPal ({merchant_id})"
