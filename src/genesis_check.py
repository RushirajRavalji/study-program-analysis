"""Check that our Destatis GENESIS API token works.

Run from the project folder:  python src/genesis_check.py
The token is read from the file .env (GENESIS_TOKEN=...). It is never printed.
"""

import os
import sys

import requests
from dotenv import load_dotenv

# The old address www-genesis.destatis.de only redirects here, so we use the new one directly.
BASE_URL = "https://genesis.destatis.de/genesisWS/rest/2020/"


def get_token():
    """Read the token from .env and stop with a clear message if it is missing."""
    load_dotenv()
    token = os.getenv("GENESIS_TOKEN")
    if not token:
        sys.exit("No GENESIS_TOKEN found. Create .env in the project folder with GENESIS_TOKEN=...")
    return token.strip()


def login_check(token):
    """Ask the API whether our login is valid. Returns the API's answer as a dict."""
    # GENESIS wants the login in the request headers, not in the URL.
    # With a token: username = token, password = empty.
    # Without the Content-Type line the server answers "400 Bad Request".
    headers = {
        "username": token,
        "password": "",
        "Content-Type": "application/x-www-form-urlencoded",
    }
    response = requests.post(BASE_URL + "helloworld/logincheck", headers=headers, timeout=30)
    response.raise_for_status()  # stop if the server answers with an HTTP error (e.g. 500)
    return response.json()


if __name__ == "__main__":
    answer = login_check(get_token())
    print("API answer:", answer.get("Status"))
