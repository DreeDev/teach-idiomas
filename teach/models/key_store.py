import base64
import ctypes
from ctypes import wintypes
import json
from pathlib import Path


class _DATA_BLOB(ctypes.Structure):
    _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_byte))]


def _dpapi_protect(raw: bytes) -> str:
    blob_in = _DATA_BLOB(len(raw), ctypes.cast(ctypes.create_string_buffer(raw), ctypes.POINTER(ctypes.c_byte)))
    blob_out = _DATA_BLOB()
    if not ctypes.windll.crypt32.CryptProtectData(ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out)):
        raise OSError("CryptProtectData failed")
    try:
        encrypted = ctypes.string_at(blob_out.pbData, blob_out.cbData)
        return base64.b64encode(encrypted).decode("ascii")
    finally:
        ctypes.windll.kernel32.LocalFree(blob_out.pbData)


def _dpapi_unprotect(b64_text: str) -> str:
    raw = base64.b64decode(b64_text.encode("ascii"))
    blob_in = _DATA_BLOB(len(raw), ctypes.cast(ctypes.create_string_buffer(raw), ctypes.POINTER(ctypes.c_byte)))
    blob_out = _DATA_BLOB()
    if not ctypes.windll.crypt32.CryptUnprotectData(ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out)):
        raise OSError("CryptUnprotectData failed")
    try:
        decrypted = ctypes.string_at(blob_out.pbData, blob_out.cbData)
        return decrypted.decode("utf-8")
    finally:
        ctypes.windll.kernel32.LocalFree(blob_out.pbData)


class KeyStore:
    """Armazena a chave de API do usuário criptografada (DPAPI) fora da pasta do projeto."""

    def __init__(self, config_dir: Path | None = None):
        self._dir = config_dir or (Path.home() / ".teach_idiomas")
        self._file = self._dir / "config.json"

    def load_api_key(self) -> str:
        if not self._file.exists():
            return ""
        try:
            data = json.loads(self._file.read_text(encoding="utf-8"))
            if "gemini_api_key_enc" in data:
                return _dpapi_unprotect(data["gemini_api_key_enc"]).strip()
            return str(data.get("gemini_api_key", "")).strip()
        except Exception:
            return ""

    def save_api_key(self, api_key: str) -> None:
        self._dir.mkdir(parents=True, exist_ok=True)
        clean_key = api_key.strip()
        try:
            payload = {"gemini_api_key_enc": _dpapi_protect(clean_key.encode("utf-8"))}
        except Exception:
            payload = {"gemini_api_key": clean_key}
        self._file.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def has_api_key(self) -> bool:
        return bool(self.load_api_key())
