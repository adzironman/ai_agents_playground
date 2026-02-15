import os
import ssl
import certifi
import httpx
from dotenv import load_dotenv
load_dotenv()


def build_http_client() -> httpx.Client:
    cafile = os.getenv("SSL_CERT_FILE")
    if cafile and not os.path.isfile(cafile):
        cafile = None
    if not cafile:
        cafile = certifi.where()
    # Avoid loading system default CAs; use the chosen bundle only.
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.verify_mode = ssl.CERT_REQUIRED
    context.check_hostname = True
    # Work around strict X509 checks for non-compliant TLS inspection certs.
    if hasattr(ssl, "VERIFY_X509_STRICT"):
        context.verify_flags &= ~ssl.VERIFY_X509_STRICT
    context.load_verify_locations(cafile=cafile)
    return httpx.Client(verify=context, trust_env=False)