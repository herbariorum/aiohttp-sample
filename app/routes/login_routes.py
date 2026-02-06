from ..views.login_views import login_get, login_post, signup_get, signup_post, logout

def login_setup_routes(app):
    app.router.add_get('/login', login_get)
    app.router.add_post('/login', login_post)
    app.router.add_get('/signup', signup_get)
    app.router.add_post('/signup', signup_post)
    app.router.add_post('/logout', logout)
