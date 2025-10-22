import uvicorn
from bootstrap.bootstrap import create_app
from core.config import config

import utils.transport
import utils.session
app = create_app()

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=config("app.host"),
        port=config("app.port"),
        reload=config("app.debug")
    )
