import aiohttp_jinja2
import logging
from aiohttp import web
from aiohttp_security import remember, forget, authorized_userid
import bcrypt
from ..models.user_model import User

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def check_password(password: str, hashed: str) -> bool:    
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

@aiohttp_jinja2.template('login.html')
async def login_get(request):
    return {}

async def login_post(request):
    data = await request.post()
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return aiohttp_jinja2.render_template('login.html', request, {"error": "Email and password required"})
    
    try:
        user = await User.get(email=email)       
        if check_password(password, user.password_hash):
            response = web.HTTPFound('/')
            await remember(request, response, str(user.id))
            return response
        else:
            return aiohttp_jinja2.render_template('login.html', request, {"error": "Invalid credentials"})
    except Exception as e:
        logging.error(f"Login error: {e}")
        return aiohttp_jinja2.render_template('login.html', request, {"error": "Invalid credentials"})

@aiohttp_jinja2.template('signup.html')
async def signup_get(request):
    return {}

async def signup_post(request):
    data = await request.post()
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    
    if not name or not email or not password:
        return web.Response(text="All fields required", status=400)
    
    try:
        existing_user = await User.get_or_none(email=email)
        if existing_user:
            return web.Response(text="User already exists", status=400)
        
        hashed = hash_password(password)
        await User.create(name=name, email=email, password_hash=hashed)
        return web.HTTPFound('/login')
    except Exception as e:
        logging.error(f"Error creating user: {e}")
        return web.Response(text="Error creating user", status=500)

async def logout(request):
    response = web.HTTPFound('/')
    await forget(request, response)
    return response

async def get_current_user(request):
    user_id = await authorized_userid(request)
    if user_id:
        try:
            user = await User.get(id=int(user_id))
            return user
        except Exception:
            pass
    return None
