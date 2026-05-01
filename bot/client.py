import hmac
import hashlib
import time
import requests
from urllib.parse import urlencode
from bot.logging_config import get_logger

logger = get_logger(__name__)

BASE_URL = "https://testnet.binancefuture.com"


class BinanceClient:
    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })

    def _sign(self, params: dict) -> dict:
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _post(self, endpoint: str, params: dict) -> dict:
        signed = self._sign(params)
        url = BASE_URL + endpoint
        logger.info(f"POST {url} | params: { {k: v for k, v in signed.items() if k != 'signature'} }")
        try:
            response = self.session.post(url, data=signed)
            response.raise_for_status()
            data = response.json()
            logger.info(f"Response: {data}")
            return data
        except requests.exceptions.HTTPError as e:
            error_body = {}
            try:
                error_body = e.response.json()
            except Exception:
                pass
            logger.error(f"HTTP error {e.response.status_code}: {error_body}")
            raise RuntimeError(f"API error {error_body.get('code', '')}: {error_body.get('msg', str(e))}")
        except requests.exceptions.ConnectionError:
            logger.error("Network connection failed.")
            raise RuntimeError("Network error: could not reach Binance Futures Testnet.")
        except requests.exceptions.Timeout:
            logger.error("Request timed out.")
            raise RuntimeError("Request timed out.")

    def place_order(self, **kwargs) -> dict:
        return self._post("/fapi/v1/order", kwargs)
