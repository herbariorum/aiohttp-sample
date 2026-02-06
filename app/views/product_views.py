import aiohttp_jinja2
import logging
from aiohttp import web
from decimal import Decimal
from urllib.parse import quote
from ..models.product_model import Product


@aiohttp_jinja2.template('products.html')
async def products(request):
    from ..views.login_views import get_current_user
    try:
        items = await Product.all()
        data = [p.to_dict() for p in items]
               
    except:
        return web.json_response({"erro": "Erro ao buscar produtos"}, status=400)

    # show optional message passed via querystring
    msg = request.query.get('msg')
    user = await get_current_user(request)
    return {"produtos": data, "message": msg, "user": user}


async def add_product(request):
    errors  = {}
    data = {}

    if request.method == 'POST':
        form = await request.post()

        data["name"] = form.get("name", "").strip()        
        data["asin"] = form.get("asin", "").strip()
        data["price"] = form.get("price", "").strip()

        if not data["name"]:
            errors["name"] = "O nome é obrigatório."
        try:
            float(data["price"])
        except ValueError:
            errors["price"] = "Preço inválido."
        if not data["asin"]:
            errors["asin"] = "ASIN é obrigatório."
        
        if errors:
            return aiohttp_jinja2.render_template(
                "add-product.html", 
                request, 
                {"errors": errors, "data": data})

        try:
            await Product.create(**data)
        except Exception as e:
            logging.error(f"Erro ao criar produto: {e}")
            return web.json_response({"erro": "Erro ao criar produto"}, status=400)
        
        msg = quote('Produto cadastrado com sucesso')
        raise web.HTTPFound(f'/products?msg={msg}')
    return aiohttp_jinja2.render_template(
        "add-product.html", 
        request, 
        {"errors": {}, "data": {}})



async def edit_product(request):
    pid = request.match_info.get('id')

    try:
        p = await Product.get(id=pid)
    except Exception:
        raise web.HTTPNotFound()

    if request.method == 'GET':
        return aiohttp_jinja2.render_template(
            "edit-product.html", 
            request, 
            {
            "data": p.to_dict(),
            "errors": {}
            }
        )
    form = await request.post()
    data = {
        "name": form.get("name", "").strip(),
        "asin": form.get("asin", "").strip(),
        "price": form.get("price", "").strip()
    }

    errors = {}

    if not data["name"]:
        errors["name"] = "O nome é obrigatório."
    if not data["asin"]:
        errors["asin"] = "ASIN é obrigatório."
    try:
        float(data["price"])
    except ValueError:
        errors["price"] = "Preço inválido."

    if errors:
        return aiohttp_jinja2.render_template(
            "edit-product.html", 
            request, 
            {
            "data": data,
            "errors": errors
            }
        )
    try:
        p.name = data["name"]
        p.asin = data["asin"]
        p.price = Decimal(data["price"] or '0')
        await p.save()
    except Exception as e:
        logging.error(f"Erro ao atualizar produto: {e}")
        return web.json_response({"erro": "Erro ao atualizar produto"}, status=400)
    msg = quote("Produto atualizado com sucesso") 
    raise web.HTTPFound(f"/products?msg={msg}")
# @aiohttp_jinja2.template('edit-product.html')
# async def edit_product_get(request):
#     pid = request.match_info.get('id')
#     try:
#         p = await Product.get(id=pid)
#     except Exception:
#         raise web.HTTPNotFound()

#     return {"product": p.to_dict()}

# async def edit_product_post(request):
#     pid = request.match_info.get('id')
#     data = await request.post()
#     try:
#         p = await Product.get(id=pid)
#         p.name = data.get('name')
#         p.asin = data.get('asin')
#         # convert price to Decimal
#         p.price = Decimal(data.get('price') or '0')
#         await p.save()
#     except Exception as e:
#         logging.error(f"Erro ao atualizar produto: {e}")
#         return web.json_response({"erro": "Erro ao atualizar produto"}, status=400)

#     msg = quote('Produto atualizado com sucesso')
#     raise web.HTTPFound(f'/products?msg={msg}')


@aiohttp_jinja2.template('del-product.html')
async def delete_product_get(request):
    pid = request.match_info.get('id')
    try:
        p = await Product.get(id=pid)
    except Exception:
        raise web.HTTPNotFound()

    return {"product": p.to_dict()}

async def delete_product_post(request):
    pid = request.match_info.get('id')
    try:
        p = await Product.get(id=pid)
        product_name = p.name
        await p.delete()
    except Exception as e:
        logging.error(f"Erro ao deletar produto: {e}")
        return web.json_response({"erro": "Erro ao deletar produto"}, status=400)

    msg = quote(f'Produto "{product_name}" removido com sucesso')
    raise web.HTTPFound(f'/products?msg={msg}')