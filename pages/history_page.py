class HistoryPage:
    URL = "http://localhost:5000/history"
    def __init__(self, page): self.page = page
    def navigate(self): self.page.goto(self.URL)
    def order_count(self): return self.page.locator('[data-testid="order-item"]').count()
    def clear(self): self.page.click('[data-testid="clear-history"]')
