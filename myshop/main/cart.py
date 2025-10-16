class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get('cart')
        if not cart:
            cart = self.session['cart'] = {}
        self.cart = cart

    def add(self, product):
        product_id = str(product.id)
        if product_id in self.cart:
            self.cart[product_id]['quantity'] += 1
        else:
            self.cart[product_id] = {
                'name': product.name,
                'price': str(product.price),
                'quantity': 1,
                'image': product.image.url if product.image else ''
            }
        self.save()

    def save(self):
        self.session.modified = True

    def remove(self, product):
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def decrement(self, product):
        product_id = str(product.id)
        if product_id in self.cart:
            if self.cart[product_id]['quantity'] <= 1:
                self.remove(product)
            else:
                self.cart[product_id]['quantity'] -= 1
                self.save()

    def clear(self):
        self.session['cart'] = {}
        self.save()
