import argparse

from session.runtime import _Handler, create_server


class GalleryHandler(_Handler):
    def do_GET(self):
        if self.path == "/ready":
            self._send(200, {"status": "ready"})
        else:
            super().do_GET()


def main():
    parser = argparse.ArgumentParser(description="Run the touch gallery API")
    parser.add_argument("--db", default="gallery.sqlite3")
    parser.add_argument("--host", choices=("127.0.0.1",), default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    with create_server(args.db, args.port) as server:
        server.RequestHandlerClass = GalleryHandler
        print(f"Listening on http://{args.host}:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            return


if __name__ == "__main__":
    main()
