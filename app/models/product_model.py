from tortoise.models import Model
from tortoise import fields

class Product(Model):
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=200)
    asin = fields.CharField(max_length=25)
    price = fields.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"Produto {self.id}: {self.name} - R${self.price:.2f}"

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "asin": self.asin,
            "price": float(self.price)
        }