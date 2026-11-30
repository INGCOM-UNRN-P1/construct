# Hoja de ruta de construct

Revisión del código en `a110783`. El objetivo inmediato es que una persona que cursa Programación 1 pueda instalar construct desde cero y completar una práctica en Windows, macOS o Linux. Esta hoja ordena el trabajo pendiente sobre las fases de [PLAN.md](PLAN.md), con las decisiones D1–D5 vigentes.

## Estado del proyecto

La CLI y la TUI ya comparten el núcleo de orquestación. La capa `construct.platform` concentra las diferencias entre sistemas, con pruebas de portabilidad y una matriz de CI para tres sistemas y dos versiones de Python. El Guest Debian tiene pruebas de arranque y del perfil estudiante. Ya existe una [planilla de laboratorio](docs/matriz_manual.md) para verificar aceleración, terminales y el recorrido completo de la práctica.

La suite local con `uv run --locked pytest -q` en Linux dio 372 pruebas aprobadas y 40 omitidas con Python 3.14. Con Python 3.12 dio 371 aprobadas, 40 omitidas y una falla en la detección de espera activa. Esa prueba pasó al repetirla de forma aislada. Las omitidas incluyen las que requieren una imagen de VM real. [Prueba de telemetría](tests/test_telemetria.py#L110)

| Hallazgo | Impacto |
| --- | --- |
| El Dockerfile usa Debian. `construct setup` pide `imagen-v0.1.0` por defecto y la consulta a GitHub del 27/11/2026 devolvió cero releases. [Dockerfile](vm_image/Dockerfile.debian) · [Selección de imagen](src/construct/core/imagenes.py#L42) · [Releases](https://github.com/INGCOM-UNRN-P1/construct/releases) | La instalación por defecto depende de un manifiesto de imagen que aún no está disponible. |
| El job `publicar` espera a `construir`. El job paralelo `e2e-tcg` verifica el Guest en Windows y macOS con un arranque directo de QEMU, por fuera de la instalación y la sesión persistente de la CLI. [Workflow](.github/workflows/imagenes.yml#L124) · [Pruebas de arranque](tests/e2e/test_arranque.py#L87) | Se puede publicar antes de completar la verificación multiplataforma. |
| Cada archivo de imagen se reemplaza por separado. En una reinstalación forzada de la misma versión, una falla intermedia puede dejar una mezcla de archivos bajo el inventario anterior. El instalador también intenta borrar la base previa al cambiar de versión, mientras el overlay de QEMU depende de esa base. [Instalador](src/construct/core/imagenes.py#L274) · [Discos](src/construct/core/discos.py) | Un corte de descarga o una actualización con la VM activa puede complicar la recuperación. |
| La sincronización adelanta `refs/construct/vm` antes de integrar los cambios en el Host y adelanta la marca de artefactos antes de copiarlos. La cola de la TUI ordena sus propios trabajos y la sesión admite varios clientes. [Sincronización](src/construct/core/sync_manager.py#L344) · [Orquestador](src/construct/core/orquestador.py#L195) · [Sesión](src/construct/core/sesion.py#L154) | Un reintento puede omitir un cambio o un artefacto pendiente. Dos comandos sobre el mismo proyecto pueden interferir entre sí. |

## Plan de acción

### 1. Validar y distribuir el Guest Debian · P0

1. Corroborá el estado de los releases y de `imagenes.yml` en GitHub. Ejecutá el workflow para un candidato en `x86_64` y `aarch64` y hacé que `publicar` dependa también de `e2e-tcg`. Conservá los registros de arranque y diagnóstico cuando falle un runner.

   **Validado (27/11/2026).** La consulta a GitHub devolvió cero releases de imagen. La corrida del 28/10 pasó en ambas arquitecturas y en Windows y macOS. El commit `a9665fb` exige que pasen ambas matrices de prueba antes de publicar y conserva el diagnóstico del Host, los resultados de pytest y los registros de QEMU si hay una falla. El candidato pasó 26 pruebas de arranque en cada runner (Linux `x86_64` y `aarch64`, Windows y macOS). La integración del perfil estudiante en `x86_64` pasó 10 pruebas y registró los dos `xfail` previstos. La publicación se omitió porque fue una corrida manual de validación. [Corrida anterior](https://github.com/INGCOM-UNRN-P1/construct/actions/runs/40710433681) · [Corrida del candidato](https://github.com/INGCOM-UNRN-P1/construct/actions/runs/45998255912)

2. Agregá a la verificación de Windows y macOS un caso corto con los artefactos del candidato, `CONSTRUCT_HOME` temporal y un proyecto nuevo. Pasá por `setup`, arranque de la sesión, compilación y sincronización básica, y `vm stop`. En el job de imagen, comprobá que se ejecutaron las pruebas requeridas si la imagen y QEMU debían estar disponibles.

   **Validado (27/11/2026).** El commit `24f2f8e` agregó una prueba que instala el artefacto en un `CONSTRUCT_HOME` temporal, arranca la VM en TCG, sincroniza una edición, la compila y comprueba el apagado. Los jobs de imagen exigen los artefactos y QEMU para las pruebas que ejecutan. La corrida pasó las 27 pruebas en cada runner de Windows y macOS, incluida la nueva prueba de CLI, y las 26 de arranque en cada arquitectura de Linux. [Prueba de CLI](tests/e2e/test_cli_guest.py) · [Corrida del candidato](https://github.com/INGCOM-UNRN-P1/construct/actions/runs/46012981578)

3. Probá la actualización desde una instalación existente antes de cambiar el valor por defecto. Instalá el candidato en una ubicación temporal, verificá todos sus archivos antes de actualizar el inventario y coordiná la activación y limpieza de la base con el ciclo de vida de QEMU. Cubrí una descarga interrumpida, una reinstalación forzada de la misma versión y la conservación de `workspace.qcow2`.

   **Validado (27/11/2026).** Los commits `0344b70` y `e73902a` activan la imagen después de verificar sus archivos, coordinan `setup` con la sesión y retiran las bases anteriores después del arranque con la nueva. Una descarga interrumpida deja activa la instalación previa. La prueba de CLI confirmó en Windows y macOS que se puede recompilar un proyecto desde el mismo `workspace.qcow2` después de reinstalar la misma versión. En Linux también se comprobó con QEMU el cambio a una base local con otro SHA-256. [Prueba de CLI](tests/e2e/test_cli_guest.py) · [Corrida del candidato](https://github.com/INGCOM-UNRN-P1/construct/actions/runs/46046604130)

4. Publicá el candidato aprobado y cambiá `IMAGEN_VERSION` cuando el manifiesto y sus archivos estén disponibles. Documentá en el README qué revisión de construct instala esa imagen, para que el laboratorio pueda repetir la prueba con la misma combinación. Verificá `construct setup` sin argumentos y `construct doctor` desde un entorno limpio.

   **Validado (30/11/2026).** El tag `imagen-v0.1.0` sobre `e52bc66` publicó el release con las imágenes `x86_64` y `aarch64`, `imagenes.json` y `SHA256SUMS`. Las notas del release registran la revisión y el protocolo, gracias al commit `0b65202`. `IMAGEN_VERSION` ya valía `0.1.0`, y el commit `e52bc66` documenta en el README y en el manual qué imagen instala cada versión de construct. La corrida pasó la construcción y el arranque en ambas arquitecturas de Linux y las pruebas de TCG en Windows y macOS antes de publicar. En Linux con KVM, `construct setup` sin argumentos instaló la imagen en un `CONSTRUCT_HOME` vacío en 29 s, y `construct doctor` quedó en verde con `mother doctor` adentro. Un proyecto en una ruta con espacio y tilde compiló y corrió. Después de `construct setup --forzar`, el mismo `workspace.qcow2` conservó el proyecto y volvió a compilar una edición. [Release](https://github.com/INGCOM-UNRN-P1/construct/releases/tag/imagen-v0.1.0) · [Corrida del release](https://github.com/INGCOM-UNRN-P1/construct/actions/runs/46412477085)

**Cierre.** Registrá el tag, las corridas exitosas por arquitectura y sistema, la instalación limpia y el resultado de la actualización con un proyecto en el disco de trabajo.

### 2. Cerrar la verificación en equipos de la cátedra · P0

1. Con el candidato del paso 1, completá la [matriz manual](docs/matriz_manual.md) en el hardware de [PLAN §5.2](PLAN.md#L321). Verificá WHPX, HVF y KVM, y registrá TCG como modo de compatibilidad. Incluí rutas con espacios y tildes, las seis terminales del checkpoint y la restauración de la terminal al salir de `jonesy` o si cae la VM.
2. Hacé una práctica de punta a punta. Instalá, editá, compilá, auditá, ejecutá con entrada interactiva, depurá, resolvé un conflicto y recuperá un archivo creado desde `construct entrar`. Ajustá los atajos o la ayuda de `doctor` según lo observado.
3. Medí por separado el tiempo en frío hasta el handshake y hasta que el IDE quede operativo. Usá como referencia los objetivos del plan, menos de 3 s y menos de 10 s con aceleración, respectivamente. Registrá Host, QEMU, versión de imagen y acelerador con cada medición.

**Cierre.** Adjuntá las planillas firmadas y verificá que se pueda completar la práctica en cada plataforma. Registrá cada desvío con su impacto y la evidencia para reproducirlo.

### 3. Hacer recuperable la sincronización · P1

1. Serializá la sincronización por proyecto entre CLI y TUI. Definí qué estado queda al cancelar una operación o al iniciar otra sobre el mismo proyecto, y conservá la compatibilidad con los repositorios internos existentes en `.construct/git`.
2. Actualizá la referencia compartida cuando el cambio ya esté integrado o cuando el conflicto haya quedado registrado de forma recuperable. Si Git falla antes de preparar la fusión, dejá el cambio disponible para el próximo intento. Conservá la detección de conflictos por archivo.
3. Copiá los artefactos a archivos temporales y confirmá sólo las copias completas. Si una transferencia falla, mantenela pendiente y mostrá qué archivo podés volver a traer con `construct sync artefactos`.

**Cierre.** Con Git real y un canal simulado, probá una falla antes de la fusión, un corte durante una descarga, un conflicto resuelto y dos clientes sobre el mismo proyecto. Verificá que el siguiente intento conserve los cambios de ambos lados y recupere los artefactos pendientes. Corré esos casos en la matriz de CI.

### 4. Hacer reproducible el perfil del cuatrimestre · P1

1. Alineá el manifiesto de la cátedra con el que consume `mother` y fijá por commit el origen del manifiesto del Guest y las referencias directas que aún siguen ramas, entre ellas `tetsuo`. Revisá `pyproject.toml` y `uv.lock` juntos. El pin actual de `yutani` apunta a `INGCOM-UNRN` tras el cambio `5efc847`, mientras que `AGENTS.md` y RF-01 especifican `INGCOM-UNRN-P1`. Confirmá el origen canónico con la cátedra y alineá configuración y documentación.
2. Hacé que CI use el lockfile en modo estricto y fijá las versiones de `ruff` y `mypy` que usa el job de calidad. Registrá en el release la revisión de construct, el protocolo y los commits de las herramientas del Guest. Revisá la prueba de espera activa bajo carga: mantené la verificación del umbral con muestras sintéticas y usá la prueba con el agente real para corroborar que entrega muestras válidas.
3. Coordiná los pendientes de `bitmaps` (orden de colores) y `nostromo`/`tetsuo` (informe ASan). Actualizá los pines y convertí los `xfail` estrictos en pruebas normales cuando pasen con la imagen candidata. Mantené el filtrado del manifiesto del Guest hasta que `mother` permita excluir construct del perfil instalado en la VM.

**Cierre.** Las dos arquitecturas informan las mismas revisiones del perfil. La CI detecta un lockfile desactualizado, y cada release permite identificar las versiones con las que se probó.

El paso 1 habilita el piloto. Usá el candidato para iniciar el paso 2 antes de habilitar su uso en la cursada. Podés avanzar con los pasos 3 y 4 en paralelo y adelantar cualquier corrección que bloquee la instalación o el recorrido del laboratorio. Contrastá cada entrega con `uv run pytest`, la matriz de CI y las pruebas reales que correspondan al cambio.
