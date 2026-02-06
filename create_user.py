import asyncio
from tortoise import Tortoise
from app.models.user_model import User
from app.views.login_views import hash_password

async def init():
    await Tortoise.init(
        db_url="sqlite://db.sqlite3",
        modules={"models": ["app.models.product_model", "app.models.user_model"]},
    )
    await Tortoise.generate_schemas()

    # Create test user
    await User.create(name='Test User', email='test@example.com', password_hash=hash_password('password'))
    print('Test user created: test@example.com / password')

    await Tortoise.close_connections()

if __name__ == '__main__':
    asyncio.run(init())