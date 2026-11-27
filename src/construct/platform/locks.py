"""Bloqueo de archivo entre procesos, liberado por el sistema al cerrar el descriptor."""

from __future__ import annotations

import errno
import sys
from collections.abc import Iterator
from contextlib import contextmanager, suppress
from pathlib import Path

if sys.platform == "win32":
    import msvcrt

    def _bloquear(fd: int) -> None:
        msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)

    def _desbloquear(fd: int) -> None:
        msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)

else:
    import fcntl

    def _bloquear(fd: int) -> None:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def _desbloquear(fd: int) -> None:
        fcntl.flock(fd, fcntl.LOCK_UN)


class BloqueoOcupado(OSError):
    """Otro descriptor tiene el bloqueo."""


@contextmanager
def exclusivo(ruta: Path) -> Iterator[None]:
    # El archivo se conserva para que todos los procesos encuentren el mismo bloqueo.
    with ruta.open("a+b") as archivo:
        archivo.seek(0)
        try:
            _bloquear(archivo.fileno())
        except OSError as error:
            if error.errno in (errno.EACCES, errno.EAGAIN):
                raise BloqueoOcupado(*error.args) from None
            raise
        try:
            yield
        finally:
            with suppress(OSError):
                _desbloquear(archivo.fileno())
