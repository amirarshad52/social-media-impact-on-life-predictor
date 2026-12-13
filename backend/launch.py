"""Serve the local production build and API together."""
import socket
import webbrowser

import uvicorn
from fastapi.staticfiles import StaticFiles

from .api import app
from .features import BASE
from .predict import load_model


if __name__ == "__main__":
    load_model()
    app.mount("/", StaticFiles(directory=BASE.parent / "frontend" / "dist", html=True))
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        url = f"http://127.0.0.1:{listener.getsockname()[1]}/"

        class LocalServer(uvicorn.Server):
            async def startup(self, sockets=None):
                await super().startup(sockets=sockets)
                if self.started:
                    print(f"Open {url}  |  Press Ctrl+C to stop.")
                    webbrowser.open(url)

        LocalServer(uvicorn.Config(app)).run(sockets=[listener])
