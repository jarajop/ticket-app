class User:
    def __init__(self, name: str):
        self.name = name

    def hello(self):
        print(f"Hello {self.name}")

    def get_name(self):
        return self.name

user = User("Cheikh")

