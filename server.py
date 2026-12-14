from pathlib import Path

import requests
from flask import Flask, request, Response, send_from_directory

BASE_DIR = Path(__file__).resolve().parent

PAWAPAY_BASE_URL = "https://api.sandbox.pawapay.io"

HOST = "127.0.0.1"
PORT = 8080

app = Flask(__name__, static_folder=None)

ALLOWED_ORIGINS = {
    "http://localhost:8080",
    "http://127.0.0.1:8080",
}

ALLOWED_HEADERS = {
    "authorization",
    "content-type",
    "accept",
    "content-digest",
    "signature",
    "signature-input",
    "accept-signature",
    "accept-digest",
}

ALLOWED_FILES = {
    "swagger-embed.html",
    "swagger-ui.css",
    "swagger-ui-bundle.js",
    "swagger-ui-standalone-preset.js",
    "favicon-16x16.png",
    "favicon-32x32.png",
    "pawaPay-openapi-detailed.json",
    "pawaPay-openapi-proxy.json",
    "pawaPay-openapi.yaml",
}

EXCLUDED_RESPONSE_HEADERS = {
    "content-encoding",
    "content-length",
    "transfer-encoding",
    "connection",
    "keep-alive",
    "set-cookie",
    "access-control-allow-origin",
    "access-control-allow-headers",
    "access-control-allow-methods",
    "access-control-allow-credentials",
    "location",
}


# --------------------------------------------------
# CORS
# --------------------------------------------------

@app.after_request
def add_cors_headers(response):

    origin = request.headers.get("Origin")

    if origin in ALLOWED_ORIGINS:
        response.headers["Access-Control-Allow-Origin"] = origin

        response.headers["Access-Control-Allow-Methods"] = (
            "GET, POST, PUT, PATCH, DELETE, HEAD, OPTIONS"
        )

        response.headers["Access-Control-Allow-Headers"] = (
            ", ".join(sorted(ALLOWED_HEADERS))
        )

        response.headers["Access-Control-Expose-Headers"] = (
            "Content-Type, Content-Digest, Signature, Signature-Input"
        )

        response.headers["Access-Control-Max-Age"] = "3600"
        response.vary.add("Origin")

    return response


# --------------------------------------------------
# Swagger UI
# --------------------------------------------------

@app.route("/")
def index():
    return send_from_directory(
        BASE_DIR,
        "swagger-embed.html"
    )


@app.route("/<filename>")
def static_files(filename):

    if filename not in ALLOWED_FILES:
        return {"error": "File not found"}, 404

    return send_from_directory(BASE_DIR, filename)


# --------------------------------------------------
# Health check
# --------------------------------------------------

@app.route("/health", methods=["GET"])
def health():
    return {
        "status": "UP",
        "service": "pawaPay Reverse Proxy",
        "upstream": PAWAPAY_BASE_URL,
    }


# --------------------------------------------------
# pawaPay Reverse Proxy
# --------------------------------------------------

@app.route(
    "/pawapay/<path:path>",
    methods=[
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
        "HEAD",
        "OPTIONS",
    ],
)
def proxy(path):

    if request.method == "OPTIONS":
        return Response(status=204)

    if any(segment in {".", ".."} for segment in path.split("/")):
        return {"error": "Invalid path"}, 400

    target_url = f"{PAWAPAY_BASE_URL}/{path}"

    headers = {
        key: value
        for key, value in request.headers.items()
        if key.lower() in ALLOWED_HEADERS
    }

    app.logger.info(
        "Proxy request: %s %s",
        request.method,
        target_url,
    )

    try:
        upstream = requests.request(
            method=request.method,
            url=target_url,
            headers=headers,
            params=list(request.args.items(multi=True)),
            data=request.get_data(),
            timeout=(10, 60),
            allow_redirects=False,
            verify=True,
        )

        app.logger.info(
            "Upstream response: HTTP %s",
            upstream.status_code,
        )

        if 300 <= upstream.status_code < 400:
            return {
                "error": "Unexpected upstream redirect"
            }, 502

        response_headers = {
            key: value
            for key, value in upstream.headers.items()
            if key.lower() not in EXCLUDED_RESPONSE_HEADERS
        }

        return Response(
            response=upstream.content,
            status=upstream.status_code,
            headers=response_headers,
        )

    except requests.exceptions.Timeout:

        app.logger.error("Upstream timeout")

        return {
            "error": "GATEWAY_TIMEOUT",
            "message": "pawaPay API did not respond in time",
        }, 504

    except requests.exceptions.SSLError:

        app.logger.error("TLS verification failed")

        return {
            "error": "SSL_ERROR",
            "message": "TLS certificate verification failed",
        }, 502

    except requests.exceptions.ConnectionError:

        app.logger.error("Upstream connection failed")

        return {
            "error": "CONNECTION_ERROR",
            "message": "Unable to connect to pawaPay API",
        }, 502

    except requests.exceptions.RequestException:

        app.logger.error("Upstream request failed")

        return {
            "error": "BAD_GATEWAY",
            "message": "An upstream communication error occurred",
        }, 502


# --------------------------------------------------
# Application startup
# --------------------------------------------------

if __name__ == "__main__":

    import logging

    logging.basicConfig(level=logging.INFO)

    print("=" * 60)
    print("pawaPay Swagger UI & Reverse Proxy")
    print("=" * 60)
    print(f"Swagger UI : http://{HOST}:{PORT}/")
    print(f"Health     : http://{HOST}:{PORT}/health")
    print(f"Proxy      : http://{HOST}:{PORT}/pawapay")
    print(f"Upstream   : {PAWAPAY_BASE_URL}")
    print("=" * 60)

    app.run(
        host=HOST,
        port=PORT,
        debug=False,
        threaded=True,
    )
