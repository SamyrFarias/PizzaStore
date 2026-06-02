class CheckoutPage:
    def __init__(self, page): self.page = page
    def pay_credit_card(self, number="4111111111111111", name="Teste Usuario", expiry="12/28", cvv="123"):
        self.page.click('[data-testid="payment-credit-card"]')
        self.page.fill('[name="card_number"]', number)
        self.page.fill('[name="card_name"]', name)
        self.page.fill('[name="card_expiry"]', expiry)
        self.page.fill('[name="card_cvv"]', cvv)
        self.page.click('[data-testid="confirm-payment"]')
    def pay_pix(self):
        self.page.click('[data-testid="payment-pix"]')
        self.page.click('[data-testid="confirm-pix"]')
