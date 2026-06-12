

class Field:
    def __init__(self, p):
        self.p = p

    def add(self, a, b):
        return (a + b) % self.p

    def sub(self, a, b):
        return (a - b) % self.p

    def mul(self, a, b):
        return (a * b) % self.p

    def pow(self, a, exp):
        return pow(a, exp, self.p)

    def inv(self, a):
        gcd, x, _ = self.ext_gcd(a, self.p)
        if gcd != 1:
            raise ValueError(f"Обратный элемент не существует для {a} (mod {self.p})")
        return x % self.p

    def div(self, a, b):
        return self.mul(a, self.inv(b))

    def ext_gcd(self, a, b):
        if b == 0:
            return a, 1, 0
        gcd, x1, y1 = self.ext_gcd(b, a % b)
        x = y1
        y = x1 - (a // b) * y1
        return gcd, x, y
