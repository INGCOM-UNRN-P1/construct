# Construir y probar

Esta sección es para quien trabaja en construct. Las convenciones están en
[`AGENTS.md`](https://github.com/INGCOM-UNRN-P1/construct/blob/main/AGENTS.md) y la hoja de ruta en
[`PLAN.md`](https://github.com/INGCOM-UNRN-P1/construct/blob/main/PLAN.md) y
[`ROADMAP.md`](https://github.com/INGCOM-UNRN-P1/construct/blob/main/ROADMAP.md).

## Entorno

```bash
git clone https://github.com/INGCOM-UNRN-P1/construct
cd construct
uv sync
uv run pytest                     # incluye el agente del Guest compilado en Linux
```

Las pruebas tienen que pasar en Windows, macOS y Linux. Lo específico de un sistema se prueba con
*fakes*, sin depender del sistema de la máquina que corre los tests.

## Imagen del Guest

Se construye en Linux con podman o docker. El canal con el agente del Guest está descrito en
[el protocolo construct-ctl](protocolo.md).

```bash
vm_image/build_vm.sh --arch x86_64 --version 0.1.0 --salida dist/imagenes
CONSTRUCT_IMAGEN_PRUEBA=dist/imagenes/x86_64 uv run pytest tests/e2e -s   # la arranca de verdad
CONSTRUCT_IMAGEN_PRUEBA=dist/imagenes/x86_64 uv run pytest \
    tests/test_student_tools_ide.py tests/test_media_artifacts.py      # el perfil estudiante entero
construct setup --imagen dist/imagenes                                 # la instala para usarla
```

`construct setup --imagen` acepta la carpeta que deja `build_vm.sh`, la de una arquitectura
(`dist/imagenes/x86_64`) o la de un release con `imagenes.json`. La versión queda como
`local-<hash del rootfs>`: si reconstruís la imagen, el mismo comando instala la nueva.

## Publicar una imagen

El workflow `imagenes.yml` construye y prueba las dos arquitecturas. Con un tag `imagen-vX.Y.Z`,
además publica el release que baja `construct setup`, pero sólo si pasaron las pruebas de arranque
en Linux y las de TCG en Windows y macOS. `vm_image/generar_manifiesto.py` arma la carpeta del
release, que también se instala localmente con `construct setup -m dist/release/imagenes.json`.

Cuando cambia la imagen por defecto, actualizá `IMAGEN_VERSION` en `src/construct/core/imagenes.py`
y la tabla de [Instalación](instalacion.md#que-imagen-instala-cada-version) y del README.

## Este manual

El sitio se arma con [MkDocs Material](https://squidfunk.github.io/mkdocs-material/) desde la
carpeta `docs/`. El workflow `docs.yml` lo construye en cada pull request y lo publica en GitHub
Pages al integrar en `main`. Para verlo en tu máquina:

```bash
uvx --from mkdocs==1.6.1 --with mkdocs-material==9.8.2 mkdocs serve
```

## Modo desarrollo

Con `[dev] habilitado = true` en `project.toml` o `CONSTRUCT_DEV=1`, `construct dev gdb [binario]`
abre el GDB del Host contra un `gdbserver` del Guest, con el sysroot de la VM y las rutas de tus
fuentes. `construct dev gdbserver` es el puente que usa (`target remote | …`).
