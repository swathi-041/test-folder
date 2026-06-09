import requests
from typing import Any, Dict, Optional

from common.logger import get_logger

logger = get_logger(__name__)

class HttpClient:
    def __init__(self, base_url: str, timeout: int = 10):
        self.base_url = base_url.rstrip("/")
        self.timeout  = timeout
        self.session  = requests.Session()

    def get(self, path: str, params: Optional[Dict] = None, headers: Optional[Dict] = None) -> Dict:
        url = f"{self.base_url}{path}"
        logger.info(f"GET {url}")
        resp = self.session.get(url, params=params, headers=headers, timeout=self.timeout)
        resp.raise_for_status()
        return resp.json()

    def post(self, path: str, payload: Any, headers: Optional[Dict] = None) -> Dict:
        url = f"{self.base_url}{path}"
        # NOTE: no structured log here — observability gap for caller attribution
        resp = self.session.post(url, json=payload, headers=headers, timeout=self.timeout)
        resp.raise_for_status()
        return resp.json()
