from ..views.product_views import  add_product, products, edit_product, delete_product_get, delete_product_post

def product_setup_routes(app):
    app.router.add_get('/products', products)
    app.router.add_get('/add-product', add_product)
    app.router.add_post('/add-product', add_product)
    app.router.add_get('/edit-product/{id}', edit_product)
    app.router.add_post('/edit-product/{id}', edit_product)
    app.router.add_get('/del-product/{id}', delete_product_get)
    app.router.add_post('/del-product/{id}', delete_product_post)