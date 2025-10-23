import os
from fastapi.templating import Jinja2Templates
from fastapi import Request

# Set up the templates directory relative to the project root
templates = Jinja2Templates(
    directory=os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "resources", "views"
    )
)

def view(template_name: str):
    """
    Render a template by dot-path, e.g., view("user.welcome") -> user/welcome.html
    Usage: return view("user.welcome")(request, context)
    """
    path = template_name.replace(".", "/") + ".html"
    def renderer(request: Request, context: dict = None):
        ctx = {"request": request}
        if context:
            ctx.update(context)
        return templates.TemplateResponse(path, ctx)
    return renderer
