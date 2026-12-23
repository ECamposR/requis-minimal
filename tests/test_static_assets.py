import os
import re
from pathlib import Path

import pytest

from app.main import static_assets, templates
from app.static_assets import StaticAssets

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = sorted((ROOT / "templates").rglob("*.html"))


@pytest.fixture
def assets(tmp_path: Path) -> StaticAssets:
    (tmp_path / "theme.css").write_text("a { color: red; }")
    return StaticAssets(tmp_path)


def test_url_incluye_hash_y_se_conserva_sin_cambios(assets: StaticAssets):
    url = assets.url("theme.css")
    assert re.fullmatch(r"/static/theme\.css\?v=[0-9a-f]{12}", url)
    assert assets.url("theme.css") == url


def test_hash_depende_del_contenido_y_no_de_la_fecha(assets: StaticAssets):
    url = assets.url("theme.css")
    os.utime(assets.directory / "theme.css", (1, 1))
    assert assets.url("theme.css") == url
    assert StaticAssets(assets.directory).url("theme.css") == url


def test_contenido_modificado_cambia_hash_sin_reiniciar(assets: StaticAssets):
    url = assets.url("theme.css")
    path = assets.directory / "theme.css"
    path.write_text("a { color: tan; }")  # mismo tamano
    os.utime(path, (2, 2))
    assert assets.url("theme.css") != url


def test_no_relee_el_contenido_si_el_archivo_no_cambio(assets: StaticAssets, monkeypatch):
    assets.warm_up()

    def fail(self):
        raise AssertionError("no debe releer el archivo")

    monkeypatch.setattr(Path, "read_bytes", fail)
    assert "?v=" in assets.url("theme.css")


def test_recurso_ausente_devuelve_url_sin_version(assets: StaticAssets):
    assert assets.url("no-existe.css") == "/static/no-existe.css"


def test_plantillas_usan_solo_el_helper_y_recursos_existentes():
    referenced = set()
    for template in TEMPLATES:
        content = template.read_text(encoding="utf-8")
        assert not re.search(r"""["']/static/""", content), f"{template.name}: usar static_url()"
        referenced.update(re.findall(r"static_url\('([^']+)'\)", content))
    assert {"app.js", "style.css", "theme.css"} <= referenced
    for path in referenced:
        assert (ROOT / "static" / path).is_file(), path


def test_helper_disponible_en_plantillas():
    html = templates.env.from_string("{{ static_url('theme.css') }}").render()
    assert html == static_assets.url("theme.css")
    assert "?v=" in html
