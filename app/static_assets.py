"""URLs de recursos estaticos versionadas por contenido (ver ADR-013)."""

import hashlib
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

HASH_LENGTH = 12
WARM_UP_SUFFIXES = {".css", ".js", ".png"}


class StaticAssets:
    """
    Genera `/static/<ruta>?v=<hash del contenido>`.

    El hash se guarda en memoria junto con la fecha y el tamano del archivo. Cada uso
    solo consulta esos metadatos; el contenido se relee unicamente si cambiaron. Asi
    un cambio de CSS/JS se ve en desarrollo sin reiniciar (`uvicorn --reload` solo
    vigila archivos .py) y no hace falta un modo distinto para produccion.
    """

    def __init__(self, directory: str | Path, url_prefix: str = "/static") -> None:
        self.directory = Path(directory)
        self.url_prefix = url_prefix.rstrip("/")
        self._cache: dict[str, tuple[tuple[int, int], str]] = {}

    def version(self, path: str) -> str:
        file_path = self.directory / path
        stat = file_path.stat()
        signature = (stat.st_mtime_ns, stat.st_size)
        cached = self._cache.get(path)
        if cached and cached[0] == signature:
            return cached[1]
        digest = hashlib.sha256(file_path.read_bytes()).hexdigest()[:HASH_LENGTH]
        self._cache[path] = (signature, digest)
        return digest

    def url(self, path: str) -> str:
        url = f"{self.url_prefix}/{path}"
        try:
            return f"{url}?v={self.version(path)}"
        except OSError:
            # Un recurso ausente no debe impedir que la pagina se muestre.
            logger.warning("static_asset_unavailable: %s", path)
            return url

    def warm_up(self) -> None:
        """Calcula los hashes al iniciar para que la primera peticion no los pague."""
        for file_path in self.directory.rglob("*"):
            if file_path.suffix in WARM_UP_SUFFIXES and file_path.is_file():
                self.url(file_path.relative_to(self.directory).as_posix())
