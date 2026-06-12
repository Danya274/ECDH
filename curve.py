from field import Field
from point import Point, INFINITY


class Curve:
    def __init__(self, a, b, p, G, n, h=1):

        self.a = a
        self.b = b
        self.p = p
        self.G = G
        self.n = n
        self.h = h
        self.field = Field(p)

        discriminant = self.field.add(
            self.field.mul(4, self.field.pow(a, 3)),
            self.field.mul(27, self.field.pow(b, 2))
        )
        if discriminant == 0:
            raise ValueError(f"Кривая вырождена: 4a³ + 27b² = 0 (mod {p})")

    def is_on_curve(self, P):
        if P.is_infinity():
            return True

        left = self.field.pow(P.y, 2)
        right = self.field.add(
            self.field.add(
                self.field.pow(P.x, 3),
                self.field.mul(self.a, P.x)
            ),
            self.b
        )
        return left == right

    def add(self, P, Q):
        if P.is_infinity():
            return Q
        if Q.is_infinity():
            return P

        if P.x == Q.x:
            if P.y == Q.y:
                return self.double(P)
            else:
                return INFINITY

        slope = self.field.div(
            self.field.sub(Q.y, P.y),
            self.field.sub(Q.x, P.x)
        )

        x3 = self.field.sub(
            self.field.sub(self.field.pow(slope, 2), P.x),
            Q.x
        )

        y3 = self.field.sub(
            self.field.mul(slope, self.field.sub(P.x, x3)),
            P.y
        )

        return Point(x3, y3)

    def double(self, P):
        if P.is_infinity():
            return INFINITY

        if P.y == 0:
            return INFINITY

        slope = self.field.div(
            self.field.add(
                self.field.mul(3, self.field.pow(P.x, 2)),
                self.a
            ),
            self.field.mul(2, P.y)
        )

        x3 = self.field.sub(
            self.field.pow(slope, 2),
            self.field.mul(2, P.x)
        )

        y3 = self.field.sub(
            self.field.mul(slope, self.field.sub(P.x, x3)),
            P.y
        )

        return Point(x3, y3)

    def scalar_mul(self, k, P):
        if k == 0:
            return INFINITY

        result = INFINITY
        addend = P

        while k:
            if k & 1:
                result = self.add(result, addend)

            addend = self.double(addend)
            k >>= 1

        return result
