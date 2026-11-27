"""Instalación y uso del Guest a través de la CLI pública, en modo TCG."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def test_cli_guest(imagen_prueba: Path, construct_home: Path, tmp_path: Path) -> None:
    proyecto = tmp_path / "proyecto"
    proyecto.mkdir()
    (proyecto / "project.toml").write_text('[vm]\naccel = "tcg"\n[sync]\nautomatico = false\n', encoding="utf-8")
    fuente = proyecto / "main.c"
    fuente.write_text('#error Falta sincronizar el cambio\n', encoding="utf-8")

    def cli(*argumentos: str) -> str:
        resultado = subprocess.run(
            [sys.executable, "-m", "construct", *argumentos], cwd=proyecto, stdin=subprocess.DEVNULL,
            capture_output=True, encoding="utf-8", errors="replace", timeout=300, check=False,
        )
        assert resultado.returncode == 0, (argumentos, resultado.stdout, resultado.stderr)
        return resultado.stdout

    setup = json.loads(cli("setup", "--imagen", str(imagen_prueba), "--json"))
    assert setup["ok"] and setup["imagen"]["descargada"], setup
    assert Path(setup["imagen"]["carpeta"]).is_relative_to(construct_home)

    try:
        cli("vm", "start")
        inicial = json.loads(cli("vm", "status", "--json"))
        assert inicial["corriendo"] and inicial["vm"]["acelerador"] == "tcg", inicial

        cli("sync", "subir")
        fuente.write_text("int main(void) { return 0; }\n", encoding="utf-8")
        pendiente = json.loads(cli("sync", "estado", "--json"))
        assert pendiente["cambios_host"] == ["main.c"], pendiente
        cli("sync", "subir")

        # Con la subida automática desactivada, compilar confirma que la VM recibió la edición.
        compilacion = json.loads(cli("build", "--json"))
        assert compilacion["ok"] and compilacion["binario"] == "programa", compilacion
        sincronizado = json.loads(cli("sync", "estado", "--json"))
        assert not sincronizado["cambios_host"] and not sincronizado["cambios_vm"], sincronizado
        actual = json.loads(cli("vm", "status", "--json"))
        assert actual["corriendo"] and actual["vm"]["pid"] == inicial["vm"]["pid"], actual
    finally:
        cli("vm", "stop")

    assert not json.loads(cli("vm", "status", "--json"))["corriendo"]
