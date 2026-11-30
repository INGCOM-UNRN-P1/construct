"""El manual de GitHub Pages (docs/) sigue a la CLI: cada comando, subcomando y opción está documentado."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

import pytest
import typer.core
import typer.main

from construct.cli import app
from construct.core import imagenes

RAIZ = Path(__file__).resolve().parents[1]
DOCS = RAIZ / "docs"


def _secciones() -> dict[str, str]:
    """Texto de cada sección `## \\`construct X\\`` de docs/comandos.md."""
    texto = (DOCS / "comandos.md").read_text(encoding="utf-8")
    partes = re.split(r"^## `construct (\w+)`\s*$", texto, flags=re.MULTILINE)
    return dict(zip(partes[1::2], partes[2::2], strict=True))


def _comandos() -> dict[str, typer.core.TyperCommand | typer.core.TyperGroup]:
    grupo = typer.main.get_command(app)
    assert isinstance(grupo, typer.core.TyperGroup)
    return dict(grupo.commands)


def _opciones(comando: typer.core.TyperCommand | typer.core.TyperGroup) -> set[str]:
    return {nombre for p in comando.params if isinstance(p, typer.core.TyperOption)
            for nombre in p.opts if nombre.startswith("--") and nombre != "--help"}


@pytest.mark.parametrize("nombre", sorted(_comandos()))
def test_cada_comando_tiene_su_seccion(nombre: str) -> None:
    secciones = _secciones()
    assert nombre in secciones, f"falta la sección de `construct {nombre}` en docs/comandos.md"
    comando = _comandos()[nombre]
    seccion = secciones[nombre]
    subcomandos = comando.commands if isinstance(comando, typer.core.TyperGroup) else {nombre: comando}
    for sub, definicion in subcomandos.items():
        if isinstance(comando, typer.core.TyperGroup):
            assert f"construct {nombre} {sub}" in seccion, f"falta `construct {nombre} {sub}` en el manual"
        for opcion in _opciones(definicion):
            assert opcion in seccion, f"falta {opcion} de `construct {nombre} {sub}` en el manual"


def test_la_navegacion_apunta_a_paginas_existentes() -> None:
    nav = re.findall(r":\s*([\w./-]+\.md)\s*$", (RAIZ / "mkdocs.yml").read_text(encoding="utf-8"), re.MULTILINE)
    assert nav
    for pagina in nav:
        assert (DOCS / pagina).is_file(), f"mkdocs.yml apunta a {pagina}, que no existe"


def test_instalacion_documenta_la_imagen_por_defecto() -> None:
    version = tomllib.loads((RAIZ / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    filas = [linea for linea in (DOCS / "instalacion.md").read_text(encoding="utf-8").splitlines()
             if linea.startswith(f"| {version} |")]
    assert len(filas) == 1, f"falta en docs/instalacion.md la fila de construct {version}"
    assert f"imagen-v{imagenes.IMAGEN_VERSION}" in filas[0]
