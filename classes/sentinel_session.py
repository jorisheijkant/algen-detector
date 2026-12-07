from oauthlib.oauth2 import TokenExpiredError
from requests.adapters import HTTPAdapter, Retry

from functions.sentinel import get_sentinel_token

TIMEOUT_IN_SECONDS = 60


class SentinelSession:
    def __init__(self, client_id: str, client_secret: str):
        self._credentials = (client_id, client_secret)
        self._connect()

    def post(self, url: str, **options):
        options.setdefault("timeout", TIMEOUT_IN_SECONDS)
        try:
            return self._oauth.post(url, **options)
        except TokenExpiredError:
            self._connect()
            return self._oauth.post(url, **options)

    def _connect(self):
        self._oauth = get_sentinel_token(*self._credentials)
        retry = Retry(total=3, read=1, backoff_factor=2, status_forcelist=[429, 502, 503], allowed_methods=["POST"])
        self._oauth.mount("https://", HTTPAdapter(max_retries=retry))
