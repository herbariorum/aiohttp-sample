from aiohttp import web
import jinja2
import aiohttp_jinja2
from aiohttp_security import setup as setup_security, SessionIdentityPolicy
from aiohttp_security.abc import AbstractAuthorizationPolicy

from aiohttp_session import setup as setup_aiohttp_session
from aiohttp_session.cookie_storage import EncryptedCookieStorage
import base64
import os
from .models.product_model import Product
from .models.user_model import User
from decimal import Decimal
import logging

from tortoise.contrib.aiohttp import register_tortoise

from .routes.produtct_routes import product_setup_routes
from .routes.static_routes import setup_static_routes
from .routes.login_routes import login_setup_routes

logging.basicConfig(level=logging.INFO)

logging.basicConfig(level=logging.INFO)

# Authorization policy
class DummyAuthorizationPolicy(AbstractAuthorizationPolicy):
    async def authorized_userid(self, identity):
        return identity
    
    async def permits(self, identity, permission, context=None):
        return True

@aiohttp_jinja2.template('index.html')
async def index(request):
    from .views.login_views import get_current_user
    user = await get_current_user(request)
    return {"user": user} 

# Generate a secret key for sessions
secret_key = base64.urlsafe_b64decode(base64.urlsafe_b64encode(os.urandom(32)))

app = web.Application()

# Setup session middleware
setup_aiohttp_session(app, EncryptedCookieStorage(secret_key))

# Setup security with SessionIdentityPolicy
setup_security(app, SessionIdentityPolicy(), DummyAuthorizationPolicy())

# Middleware to add user to template context
@web.middleware
async def user_context_middleware(request, handler):
    from .views.login_views import get_current_user
    user = await get_current_user(request)
    request['user'] = user
    return await handler(request)

# Middleware to protect routes - requires authentication
@web.middleware
async def auth_middleware(request, handler):
    from .views.login_views import get_current_user
    
    # Rotas públicas que não requerem autenticação
    public_routes = ['/login', '/signup', '/logout', '/static']
    
    # Verifica se a rota é pública
    is_public = any(request.path.startswith(route) for route in public_routes)
    
    if is_public:
        return await handler(request)
    
    # Verifica se o usuário está logado
    user = await get_current_user(request)
    
    if not user:
        # Se não estiver logado, redireciona para login
        return web.HTTPFound('/login')
    
    return await handler(request)

app.middlewares.append(user_context_middleware)
app.middlewares.append(auth_middleware)

aiohttp_jinja2.setup(
    app,
    loader=jinja2.PackageLoader( 'app' , 'templates')
)

register_tortoise(
    app,
    db_url="sqlite://db.sqlite3",
    modules={"models": ["app.models.product_model", "app.models.user_model"]},
    generate_schemas=True,
)

app.add_routes([
    web.get('/', index)
])
product_setup_routes(app)
setup_static_routes(app)
login_setup_routes(app)



if __name__ == '__main__':
    web.run_app(app, host='127.0.0.1', port=8000)
