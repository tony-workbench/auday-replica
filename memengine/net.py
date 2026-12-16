"""HTTPS for every outbound call.

The python.org installer for macOS ships without CA certificates until its "Install
Certificates.command" is run, so a fresh Mac fails every download with CERTIFICATE_VERIFY_FAILED.
Verify against certifi's bundle instead.

API calls carry a key and the user's words, so they never follow a redirect: urllib would repeat
the key to whatever host the answer names. Only public downloads follow one.
"""

import shutil
import ssl
import urllib.error
import urllib.request
from http.client import HTTPResponse
from pathlib import Path
from urllib.parse import urlparse

import certifi

TLS = ssl.create_default_context(cafile=certifi.where())


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args: object) -> None:
        return None          # urllib then raises the 3xx answer as an HTTPError


_API = urllib.request.build_opener(urllib.request.HTTPSHandler(context=TLS), _NoRedirect)


def urlopen(request: urllib.request.Request, timeout: float) -> HTTPResponse:
    try:
        return _API.open(request, timeout=timeout)
    except ConnectionError as error:        # the service hung up without an answer
        raise urllib.error.URLError(error) from error


def host(url: str) -> str:
    """The "host:port" a key belongs to, or "" for an address without one."""
    return urlparse(url).netloc.rpartition("@")[2].lower()


def explain(error: Exception, service: str) -> str:
    """What went wrong with a call to `service` (for example "AI service"), and what to do about it."""
    if isinstance(error, urllib.error.HTTPError):
        if error.code in (401, 403):
            return f"The {service} refused the API key ({error.code}). Check the key in Settings."
        if error.code == 404:
            return f"The {service} has no such address or model (404). Check both in Settings."
        if error.code == 429:
            return f"The {service} is busy or its quota is used up (429). Try again later."
        return f"The {service} answered with an error ({error.code}). Try again, or check its address in Settings."
    if isinstance(error, (urllib.error.URLError, TimeoutError, ConnectionError)):
        return f"The {service} did not answer. Check that it is running and its address in Settings."
    return str(error)


def download(url: str, path: str | Path, timeout: float = 600) -> None:
    """Save `url` to `path` (urlretrieve cannot take an SSL context)."""
    request = urllib.request.Request(url, headers={"User-Agent": "auday-replica"})
    with urllib.request.urlopen(request, timeout=timeout, context=TLS) as response, open(path, "wb") as out:
        shutil.copyfileobj(response, out)
