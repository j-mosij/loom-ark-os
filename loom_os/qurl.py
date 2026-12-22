"""qurl — quantum-aware curl hybrid (stdlib urllib + optional weave headers)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass
class QurlResult:
    ok: bool
    status: int
    url: str
    body: bytes
    headers: Dict[str, str]
    error: Optional[str] = None

    def text(self, encoding: str = "utf-8") -> str:
        return self.body.decode(encoding, errors="replace")

    def json(self) -> Any:
        return json.loads(self.text())


def qurl(
    url: str,
    method: str = "GET",
    data: bytes | None = None,
    headers: Dict[str, str] | None = None,
    weave_id: str | None = None,
    vault_sha256: str | None = None,
    timeout: float = 15.0,
) -> QurlResult:
    hdrs = {
        "User-Agent": "loom-os-qurl/0.1",
        "Accept": "application/json, text/plain, */*",
    }
    if headers:
        hdrs.update(headers)
    if weave_id:
        hdrs["X-Loom-Weave-Id"] = weave_id
    if vault_sha256:
        hdrs["X-Loom-Vault-SHA256"] = vault_sha256

    req = urllib.request.Request(url, data=data, headers=hdrs, method=method.upper())
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read()
            rh = {k: v for k, v in resp.headers.items()}
            return QurlResult(ok=True, status=getattr(resp, "status", 200), url=url, body=body, headers=rh)
    except urllib.error.HTTPError as e:
        body = e.read() if hasattr(e, "read") else b""
        return QurlResult(ok=False, status=e.code, url=url, body=body, headers={}, error=str(e))
    except Exception as e:
        return QurlResult(ok=False, status=0, url=url, body=b"", headers={}, error=str(e))
