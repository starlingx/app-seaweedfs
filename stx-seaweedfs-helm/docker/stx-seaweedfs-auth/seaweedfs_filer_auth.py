#
# Copyright (c) 2025 Wind River Systems, Inc.
#
# SPDX-License-Identifier: Apache-2.0
#

import os
import logging

from flask import Flask, request, Response
import requests

logging.basicConfig(level=logging.INFO)
LOG = logging.getLogger(__name__)

app = Flask(__name__)

AUTH_URL = os.environ["OS_AUTH_URL"].rstrip("/")
ADMIN_ROLE = os.environ.get("ADMIN_ROLE_NAME", "admin")


@app.route("/auth", methods=["GET"])
def auth():
    token = request.headers.get("X-Auth-Token")
    if not token:
        LOG.info("Auth failed: missing X-Auth-Token")
        return Response("Missing X-Auth-Token", status=401)

    headers = {
        "X-Auth-Token": token,
        "X-Subject-Token": token,
    }

    try:
        r = requests.get(
            f"{AUTH_URL}/auth/tokens",
            headers=headers,
            timeout=3,
        )
    except Exception as e:
        LOG.error("Auth error talking to Keystone: %s", e)
        return Response("Auth backend error", status=503)

    if r.status_code != 200:
        LOG.info("Auth failed: invalid token (status %s)", r.status_code)
        return Response("Invalid token", status=403)

    data = r.json()
    roles = [role.get("name") for role in data.get("token", {}).get("roles", [])]
    LOG.info("Token roles: %s", roles)

    if ADMIN_ROLE not in roles:
        LOG.info("Auth failed: required role %s not in %s", ADMIN_ROLE, roles)
        return Response("Forbidden", status=403)

    return Response(status=200)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=9000)

