class RegisterPage:
    URL = "http://localhost:5000/register"
    def __init__(self, page): self.page = page
    def register(self, name, email, password):
        self.page.goto(self.URL)
        self.page.fill('[name="name"]', name)
        self.page.fill('[name="email"]', email)
        self.page.fill('[name="password"]', password)
        self.page.click('[type="submit"]')
        self.page.wait_for_url("http://localhost:5000/")
