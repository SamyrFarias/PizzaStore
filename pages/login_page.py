class LoginPage:
    URL = "http://localhost:5000/"
    def __init__(self, page): self.page = page
    def navigate(self): self.page.goto(self.URL)
    def login(self, email, password):
        self.navigate()
        self.page.fill('[name="email"]', email)
        self.page.fill('[name="password"]', password)
        self.page.click('[type="submit"]')
        self.page.wait_for_url("http://localhost:5000/menu")
