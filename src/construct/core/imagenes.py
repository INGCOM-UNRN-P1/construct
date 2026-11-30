"""Imágenes del Guest: manifiesto publicado, descarga verificada e inventario local (PLAN Fases 1 y 2).

El CI publica, junto con cada versión de la imagen, un manifiesto JSON:

```json
{
  "schema_version": "1.0.0",
  "version": "0.1.0",
  "protocolo": 1,
  "imagenes": {
    "x86_64":  {"archivos": [{"nombre": "vmlinuz", "url": "vmlinuz-x86_64", "sha256": "…", "tamano": 123},
                             {"nombre": "rootfs.qcow2", "url": "rootfs-x86_64.qcow2", "sha256": "…"}]},
    "aarch64": {"archivos": […]}
  }
}
```

Las `url` relativas se resuelven contra la del manifiesto (así sirven igual un *release* de GitHub
que una carpeta local con `file://`). La imagen se descarga a una carpeta aparte y sólo se activa en
`instaladas.json` después de verificar el SHA-256 de todos sus archivos.
"""

from __future__ import annotations

import hashlib
import http.client
import ipaddress
import json
import os
import re
import shutil
import tempfile
import urllib.error
import urllib.request
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlsplit

from construct.platform import locks
from construct.platform.host_info import Arquitectura

SCHEMA_MANIFIESTO = "1.0.0"
IMAGEN_VERSION = "0.1.0"
"""Versión de la imagen del Guest que usa esta versión de construct (tag `imagen-v<versión>`)."""
MANIFIESTO_POR_DEFECTO = (
    f"https://github.com/INGCOM-UNRN-P1/construct/releases/download/imagen-v{IMAGEN_VERSION}/imagenes.json"
)
"""Fijado a una versión (no `latest`): construct y su imagen cambian juntos, como el protocolo."""
VARIABLE_MANIFIESTO = "CONSTRUCT_MANIFIESTO"
INVENTARIO = "instaladas.json"
PROTOCOLOS_SOPORTADOS = frozenset({1})
"""Versiones del protocolo construct-ctl (PLAN §3.2) que entiende este Host."""
BLOQUE = 1024 * 1024
_NOMBRE_SEGURO = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
"""Nombres de archivo y versiones del manifiesto: nada de rutas ni «..» (se usan como nombres locales)."""
TIMEOUT_S = 30

Progreso = Callable[[str, int, int | None], None]
"""(nombre del archivo, bytes bajados, total o None)."""


class ErrorDeImagen(ValueError):
    """No se pudo obtener, verificar o encontrar la imagen del Guest."""


@contextmanager
def uso_exclusivo(directorio: Path) -> Iterator[None]:
    """Comparte el bloqueo del inventario entre la instalación y la sesión de QEMU."""
    try:
        directorio.mkdir(parents=True, exist_ok=True)
        with locks.exclusivo(directorio / "uso.lock"):
            yield
    except locks.BloqueoOcupado:
        raise ErrorDeImagen("la VM está en uso o ya hay una instalación en curso. "
                            "Esperá a que termine o apagá la VM con `construct vm stop` y volvé a intentar.") from None


@dataclass(frozen=True)
class ArchivoDeImagen:
    nombre: str
    url: str
    sha256: str
    tamano: int | None = None


@dataclass(frozen=True)
class Manifiesto:
    version: str
    protocolo: int
    imagenes: dict[Arquitectura, tuple[ArchivoDeImagen, ...]]
    origen: str


def url_del_manifiesto(entorno: dict[str, str] | None = None, explicita: str | None = None) -> str:
    entorno = dict(os.environ) if entorno is None else entorno
    return explicita or entorno.get(VARIABLE_MANIFIESTO) or MANIFIESTO_POR_DEFECTO


def _como_url(origen: str) -> str:
    """Acepta una URL o una ruta local (la convierte a `file://`)."""
    if "://" in origen:
        return origen
    return Path(origen).resolve().as_uri()


def _es_loopback(url: str) -> bool:
    host = urlsplit(url).hostname or ""
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


_SIN_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _abrir(url: str) -> Any:
    # Detrás de un proxy (http_proxy/https_proxy) las descargas lo usan; el loopback nunca, porque
    # urllib no entiende rangos como 127.0.0.0/8 en no_proxy y lo mandaría al proxy.
    abrir = _SIN_PROXY.open if _es_loopback(url) else urllib.request.urlopen
    try:
        return abrir(url, timeout=TIMEOUT_S)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            raise ErrorDeImagen(f"no hay nada publicado en {url} (¿todavía no se publicó una imagen?).") from None
        raise ErrorDeImagen(f"el servidor respondió {error.code} al pedir {url}.") from None
    except (urllib.error.URLError, OSError) as error:
        motivo = getattr(error, "reason", error)
        raise ErrorDeImagen(f"no se pudo descargar {url} ({motivo}): revisá tu conexión a internet.") from None


def parsear_manifiesto(datos: Any, origen: str) -> Manifiesto:
    if not isinstance(datos, dict) or not isinstance(datos.get("imagenes"), dict):
        raise ErrorDeImagen(f"el manifiesto {origen} no tiene la forma esperada (falta «imagenes»).")
    if str(datos.get("schema_version", "")).split(".")[0] != SCHEMA_MANIFIESTO.split(".")[0]:
        raise ErrorDeImagen(
            f"el manifiesto {origen} usa el esquema {datos.get('schema_version')!r} y esta versión de construct "
            f"entiende el {SCHEMA_MANIFIESTO}: actualizá construct con `uv tool upgrade construct`."
        )
    version = str(datos.get("version", ""))
    if not _NOMBRE_SEGURO.fullmatch(version) or ".." in version:
        raise ErrorDeImagen(f"el manifiesto {origen} tiene una versión inválida ({version!r}).")
    imagenes: dict[Arquitectura, tuple[ArchivoDeImagen, ...]] = {}
    for nombre_arq, imagen in datos["imagenes"].items():
        try:
            arq = Arquitectura(nombre_arq)
            archivos = tuple(
                ArchivoDeImagen(nombre=a["nombre"], url=urljoin(origen, a["url"]), sha256=a["sha256"].lower(),
                                tamano=a.get("tamano"))
                for a in imagen["archivos"]
            )
        except (ValueError, KeyError, TypeError, AttributeError):
            raise ErrorDeImagen(f"el manifiesto {origen} tiene una entrada inválida para «{nombre_arq}».") from None
        for archivo in archivos:
            if not _NOMBRE_SEGURO.fullmatch(archivo.nombre) or ".." in archivo.nombre:
                raise ErrorDeImagen(f"el manifiesto {origen} tiene un nombre de archivo inválido ({archivo.nombre!r}).")
        imagenes[arq] = archivos
    return Manifiesto(version=version, protocolo=int(datos.get("protocolo", 0)),
                      imagenes=imagenes, origen=origen)


def obtener_manifiesto(origen: str) -> Manifiesto:
    url = _como_url(origen)
    with _abrir(url) as respuesta:
        try:
            datos = json.loads(respuesta.read().decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ErrorDeImagen(f"el manifiesto {url} no es un JSON válido.") from None
    return parsear_manifiesto(datos, url)


ARCHIVOS_DE_IMAGEN = ("vmlinuz", "initramfs", "rootfs.qcow2")
"""Lo que deja `vm_image/build_vm.sh` por arquitectura y lo que arranca la sesión."""


def _sha256(ruta: Path) -> str:
    suma = hashlib.sha256()
    with ruta.open("rb") as archivo:
        while bloque := archivo.read(BLOQUE):
            suma.update(bloque)
    return suma.hexdigest()


def manifiesto_local(carpeta: Path, arquitectura: Arquitectura) -> Manifiesto:
    """Manifiesto de una imagen construida en esta máquina (`construct setup --imagen`).

    Acepta la carpeta de un release (con `imagenes.json`), la salida de `build_vm.sh` (con una
    subcarpeta por arquitectura) o directamente la carpeta de una arquitectura con `vmlinuz`,
    `initramfs` y `rootfs.qcow2`. La versión queda como `local-<12 del SHA-256 del rootfs>`, así
    una imagen reconstruida se vuelve a instalar sola.
    """
    if not carpeta.is_dir():
        raise ErrorDeImagen(f"no existe la carpeta {carpeta}.")
    if (carpeta / "imagenes.json").is_file():
        return obtener_manifiesto(str(carpeta / "imagenes.json"))
    if (carpeta / arquitectura.value).is_dir():
        carpeta = carpeta / arquitectura.value
    elif carpeta.name in {a.value for a in Arquitectura} and carpeta.name != arquitectura.value:
        raise ErrorDeImagen(f"{carpeta} es una imagen {carpeta.name} y este Host necesita una {arquitectura.value}.")
    if faltan := [n for n in ARCHIVOS_DE_IMAGEN if not (carpeta / n).is_file()]:
        raise ErrorDeImagen(f"a {carpeta} le falta {', '.join(faltan)}: pasá la carpeta que dejó "
                            f"`vm_image/build_vm.sh` (o su subcarpeta {arquitectura.value}).")
    archivos = tuple(ArchivoDeImagen(nombre=n, url=(carpeta / n).resolve().as_uri(), sha256=_sha256(carpeta / n),
                                     tamano=(carpeta / n).stat().st_size)
                     for n in ARCHIVOS_DE_IMAGEN)
    version = "local-" + archivos[-1].sha256[:12]
    return Manifiesto(version=version, protocolo=max(PROTOCOLOS_SOPORTADOS), imagenes={arquitectura: archivos},
                      origen=carpeta.resolve().as_uri())


# --- Inventario local ----------------------------------------------------------------------------


@dataclass(frozen=True)
class ImagenInstalada:
    arquitectura: Arquitectura
    version: str
    protocolo: int
    carpeta: Path
    archivos: dict[str, str]
    """nombre → sha256."""

    def ruta(self, nombre: str) -> Path:
        return self.carpeta / nombre

    def completa(self) -> bool:
        return set(ARCHIVOS_DE_IMAGEN) <= self.archivos.keys() and all(
            self.ruta(nombre).is_file() for nombre in self.archivos
        )


def _leer_inventario(directorio: Path) -> dict[str, Any]:
    archivo = directorio / INVENTARIO
    try:
        datos = json.loads(archivo.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, json.JSONDecodeError):
        raise ErrorDeImagen(f"{archivo} está dañado: borralo y ejecutá `construct setup` de nuevo.") from None
    return datos if isinstance(datos, dict) else {}


def instalada(directorio: Path, arquitectura: Arquitectura) -> ImagenInstalada | None:
    entrada = _leer_inventario(directorio).get(arquitectura.value)
    if not isinstance(entrada, dict):
        return None
    version = str(entrada.get("version", ""))
    nombre = str(entrada.get("carpeta", version))
    if not _NOMBRE_SEGURO.fullmatch(nombre) or ".." in nombre:
        raise ErrorDeImagen(f"el inventario de imágenes en {directorio} tiene una carpeta inválida.")
    return ImagenInstalada(arquitectura, version, int(entrada.get("protocolo", 0)),
                           directorio / arquitectura.value / nombre, dict(entrada.get("archivos", {})))


def _guardar_inventario(directorio: Path, inventario: dict[str, Any]) -> None:
    temporal = directorio / (INVENTARIO + ".parcial")
    try:
        temporal.write_text(json.dumps(inventario, indent=2, ensure_ascii=False), encoding="utf-8")
        os.replace(temporal, directorio / INVENTARIO)
    except OSError:
        temporal.unlink(missing_ok=True)
        raise


def _anteriores(entrada: dict[str, Any]) -> list[str]:
    anteriores = entrada.get("anteriores")
    if not isinstance(anteriores, list):
        return []
    return [nombre for nombre in anteriores
            if isinstance(nombre, str) and _NOMBRE_SEGURO.fullmatch(nombre) and ".." not in nombre]


def retirar_anteriores(directorio: Path, imagen: ImagenInstalada) -> None:
    """Libera bases anteriores después de que QEMU arrancó con la actual, bajo el bloqueo."""
    inventario = _leer_inventario(directorio)
    entrada = inventario[imagen.arquitectura.value]
    anteriores = _anteriores(entrada)
    pendientes = []
    for nombre in anteriores:
        if nombre != imagen.carpeta.name:
            carpeta = imagen.carpeta.with_name(nombre)
            shutil.rmtree(carpeta, ignore_errors=True)
            if carpeta.exists():
                pendientes.append(nombre)
    if pendientes != anteriores:
        entrada["anteriores"] = pendientes
        _guardar_inventario(directorio, inventario)


# --- Descarga ------------------------------------------------------------------------------------


def _descargar(archivo: ArchivoDeImagen, destino: Path, progreso: Progreso | None) -> None:
    suma = hashlib.sha256()
    bajados = 0
    try:
        with _abrir(archivo.url) as respuesta, destino.open("wb") as salida:
            total = archivo.tamano or (int(respuesta.headers["Content-Length"])
                                       if respuesta.headers.get("Content-Length") else None)
            while bloque := respuesta.read(BLOQUE):
                salida.write(bloque)
                suma.update(bloque)
                bajados += len(bloque)
                if progreso is not None:
                    progreso(archivo.nombre, bajados, total)
        if suma.hexdigest() != archivo.sha256:
            raise ErrorDeImagen(
                f"{archivo.nombre} se bajó dañado (el SHA-256 no coincide): ejecutá `construct setup` de nuevo."
            )
    except (OSError, http.client.HTTPException) as error:
        raise ErrorDeImagen(f"no se pudo completar {archivo.nombre} ({error}): ejecutá `construct setup` de nuevo.") from None


def instalar(manifiesto: Manifiesto, arquitectura: Arquitectura, directorio: Path, *, forzar: bool = False,
             progreso: Progreso | None = None) -> tuple[ImagenInstalada, bool]:
    """Baja la imagen de `arquitectura` si hace falta; devuelve (imagen, si se descargó algo)."""
    if manifiesto.protocolo not in PROTOCOLOS_SOPORTADOS:
        raise ErrorDeImagen(
            f"la imagen {manifiesto.version} usa el protocolo {manifiesto.protocolo} y esta versión de construct "
            "no lo soporta: actualizá construct con `uv tool upgrade construct`."
        )
    archivos = manifiesto.imagenes.get(arquitectura)
    if not archivos:
        disponibles = ", ".join(a.value for a in manifiesto.imagenes) or "ninguna"
        raise ErrorDeImagen(f"el manifiesto {manifiesto.origen} no trae una imagen {arquitectura.value} "
                            f"(trae: {disponibles}).")
    esperados = {a.nombre: a.sha256 for a in archivos}
    if faltan := set(ARCHIVOS_DE_IMAGEN) - esperados.keys():
        raise ErrorDeImagen(f"al manifiesto {manifiesto.origen} le faltan archivos para {arquitectura.value}: "
                            f"{', '.join(sorted(faltan))}.")
    if len(esperados) != len(archivos):
        raise ErrorDeImagen(f"el manifiesto {manifiesto.origen} repite archivos para {arquitectura.value}.")
    try:
        with uso_exclusivo(directorio):
            previa = instalada(directorio, arquitectura)
            if not forzar and previa is not None and previa.version == manifiesto.version \
                    and previa.protocolo == manifiesto.protocolo and previa.archivos == esperados and previa.completa():
                return previa, False

            inventario = _leer_inventario(directorio)
            anteriores = [] if previa is None else [*_anteriores(inventario[arquitectura.value]), previa.carpeta.name]
            raiz = directorio / arquitectura.value
            raiz.mkdir(exist_ok=True)
            carpeta = raiz / Path(tempfile.mkdtemp(prefix="instalacion-", dir=raiz)).name
            try:
                for archivo in archivos:
                    _descargar(archivo, carpeta / archivo.nombre, progreso)
            except BaseException:
                shutil.rmtree(carpeta, ignore_errors=True)
                raise

            imagen = ImagenInstalada(arquitectura, manifiesto.version, manifiesto.protocolo, carpeta, esperados)
            inventario[arquitectura.value] = {"version": imagen.version, "protocolo": imagen.protocolo,
                                            "carpeta": carpeta.name, "archivos": esperados, "anteriores": anteriores}
            try:
                _guardar_inventario(directorio, inventario)
            except OSError:
                shutil.rmtree(carpeta, ignore_errors=True)
                raise
            return imagen, True
    except OSError as error:
        raise ErrorDeImagen(f"no se pudo instalar la imagen en {directorio} ({error}).") from None
