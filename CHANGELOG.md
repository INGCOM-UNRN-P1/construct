# Changelog

Todos los cambios notables de este proyecto se documentan en este archivo.
Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/);
versiones según [SemVer](https://semver.org/lang/es/).

## [2027-A.0] - 2026-12-02

### Agregado

- **ui**: la vista de memoria se actualiza en cada paso, con números, líneas y eventos (`3d869b6`)
- **gdb**: memoria de bishop en cada parada de la depuración (Ola 42) (`4fc2a5d`)
- **cli**: construct entrar, la terminal del entorno en la vm (`122c0aa`)
- **sync**: traer los archivos nuevos al salir de una sesión interactiva (`676c681`)
- **vm-image**: el entorno de la cátedra dentro de la vm (`9b6f072`)
- **setup**: instalar una imagen local con construct setup --imagen (`425b46a`)
- **cli**: construct jonesy con la terminal en crudo sobre la vm (`fc5aa59`)
- **platform**: modo crudo de la terminal en posix y windows (`163d4e0`)
- **ui**: ide textual de cuatro cuadrantes y construct ui (`799655d`)
- **bridge**: guardar el script reproductor de hal del último crash (`424e9d1`)
- **ui**: explicar un hallazgo con yutani.ia desde el host (`5ccae1d`)
- **ui**: lectura y dibujo de los bmp de bitmaps y los wav de sonido (`842daf4`)
- **ui**: keymap portable con alternativas y [teclas] en project.toml (`6cef300`)
- **gdb**: depuración y fotos de bishop desde el orquestador (`2499eee`)
- **sync**: ver las tres versiones de un conflicto y elegir una (`cbe73bf`)
- **bridge**: bus de comandos y eventos con el orquestador de la interfaz (`ffa22fa`)
- **doctor**: encadenar mother doctor del perfil estudiante en la vm (`1d0c921`)
- **gdb**: cliente gdb/mi con backends guest y host, y construct dev gdb (`03abc28`)
- **vm-image**: guest debian con systemd en lugar de alpine (`525e73c`)
- **telemetry**: muestras de /proc y libconstruct_preload como hallazgos (`e96ea88`)
- **bridge**: construct build, check, fix, run, test y sync sobre la vm (`c5ff6a5`)
- **sync**: sincronización host-vm con git y fusión de 3 vías (`0add420`)
- **vm**: sesión de vm persistente, canal asyncio y construct vm (`693c5d9`)
- **vm**: línea de qemu, discos de trabajo y qemu-img en el doctor (`ba6ee62`)
- **vm-image**: imagen alpine multiarquitectura del guest (`ae519a1`)
- **agent**: agente del guest y protocolo construct-ctl v1 (`99feda1`)
- **setup**: preparación del host y descarga verificada de la imagen del guest (`9915df5`)
- **platform**: procesos ligados a construct, visores del host y rutas cortas (`a5572c0`)
- **doctor**: diagnóstico del host con remediación por sistema (`88bb6fa`)
- **config**: lectura y validación de project.toml (`e12ab8f`)
- **platform**: capa de plataforma del host para windows, macos y linux (`1c47d5f`)

### Cambiado

- **sync**: reducir viajes al agente y subprocesos git en sincronización Host-VM (`931b7ff`)
- **arranque**: optimizar cmdline del kernel Guest y sondeo adaptativo de sesión (`70713ab`)

### Corregido

- **platform**: reconocer la rama windows del bloqueo al verificar tipos (`e73902a`)
- **vm-image**: activar las imágenes del guest de forma atómica (`0344b70`)
- **mensajes**: unificar términos con el apunte (lazo, tiempo límite, falla) (`5aff263`)
- **vm-image**: perfil del guest sin construct y jonesy con rust 1.88 (`0edb472`)
- **vm-image**: no dejar construct instalado dentro del guest (`c7d5b87`)
- **doctor**: no contar el doctor de construct dentro de la vm (`9b9c008`)
- **bridge**: no perder la entrada que llega mientras el programa compila (`12235d8`)
- **bridge**: no dar por pasado tetsuo sin json y corregir escape en fake (`8249d91`)
- **platform**: tolerar detalle de kvm no disponible en hosts no linux (`b602302`)
- **vm**: barras normales en las rutas de opciones de qemu (`1503d19`)
- **vm-image**: formatear el disco de trabajo, hostname y tetsuo (`f259ae6`)
- **setup**: manifiesto por defecto fijado a la versión de imagen compatible (`48a2e98`)

### Documentación

- **plan**: usar URL de GitHub para enlace al entorno (`3069626`)
- **vm-image**: registrar la publicación de la imagen 0.1.0 (`1f9d421`)
- **cli**: agregar el manual de la herramienta con mkdocs (`d35c415`)
- **vm-image**: documentar qué imagen del guest instala cada versión (`e52bc66`)
- **vm-image**: registrar la validación de la actualización del guest (`e35e69f`)
- **vm-image**: registrar la validación de la cli en el roadmap (`184fb80`)
- **readme**: actualizar información de contacto (`f23c488`)
- **construct**: siguientes pasos después del push (`5e2130a`)
- **construct**: instalación por sistema, matriz manual y estado de la fase 6 (`401852a`)
- **construct**: estado de la fase 5 y construct jonesy (`55dc8cf`)
- **construct**: estado de la fase 4 y uso de construct ui (`6db8697`)
- **construct**: estado de la fase 3, guest debian y uso de la cli (`e66e50a`)
- **construct**: estado de la fase 2, protocolo multiplexado por id y uso de la imagen (`a7cc161`)
- **construct**: setup en el readme, changelog y estado de la fase 1 (`040724a`)
- **spec**: doctor --json con el sobre común de yutani.doctor (`e9f2d59`)
- **plan**: binarios.py reemplaza a qemu_locator.py (`8d35231`)
- **construct**: especificación y plan de implementación multiplataforma (`40d797e`)

### Mantenimiento

- **ci**: publicar el manual en github pages (`38e62cf`)
- **vm-image**: registrar la revisión de construct en el release de la imagen (`0b65202`)
- **vm-image**: verificar el recorrido de la cli en tcg (`24f2f8e`)
- **vm-image**: exigir las pruebas multiplataforma antes de publicar (`a9665fb`)
- **workflows**: actualizar actions a versiones con Node.js 24 (`a110783`)
- **deps**: actualizar pin de yutani a 6e42d7ab (`65926ab`)
- **deps**: apuntar yutani a INGCOM-UNRN (`5efc847`)
- **workflows**: actualizar setup-uv a v7 para soporte nativo de Node 24 (`718455b`)
- **cli**: saltar ejecución de bash en host windows para entrar con comando (`1efd5ef`)
- **vm-image**: integración del perfil sólo en runners con kvm (`36cbb54`)
- **vm-image**: latidos en la conexión del e2e de arranque (`ee94351`)
- **vm-image**: integración con kvm y arranque en tcg en windows y macos (`81afc84`)
- **bridge**: suites de integración del perfil estudiante con la vm real (`38957f5`)
- **agent**: más margen para el apagado del agente en los tests (`0a843c0`)
- **vm-image**: script de cgroups sin concatenación implícita (`96c6c5f`)
- **vm-image**: construir, arrancar y publicar las imágenes x86_64 y aarch64 (`76df4d5`)
- **vm-image**: arranque real de la imagen con el protocolo construct-ctl (`36488b6`)
- **construct**: tests en ubuntu, windows y macos con python 3.12 y 3.13 (`dda22d5`)
- **construct**: paquete con uv, hatchling y yutani fijado por commit (`e341def`)
- **construct**: instrucciones de trabajo para agentes (`4deb30b`)

### Otros

- Fix command syntax for running the program (`4a53c1b`)
- Fix markdown formatting for directory creation commands (`b3c1d1d`)

## [No publicado]

### Agregado

- **platform**: capa de plataforma del Host (sistema, arquitectura real, WSL, aceleración KVM/WHPX/HVF/TCG,
  búsqueda de QEMU/Git/GDB, carpetas por sistema y consola UTF-8).
- **doctor**: `construct doctor [--json] [--dev]` con remediación por sistema y distro.
- **config**: lectura y validación de `project.toml` (`[vm]`, `[sync]`, `[dev]`).
- **setup**: `construct setup` prepara las carpetas, diagnostica el Host y baja la imagen del Guest de su
  arquitectura desde un manifiesto publicado, con verificación SHA-256 e inventario local.
- **doctor**: chequeo de la imagen del Guest instalada.
- **agent**: agente del Guest `construct_daemon` y protocolo `construct-ctl` v1 (`docs/protocolo.md`).
- **vm-image**: imagen Debian (systemd) x86_64/aarch64 con el perfil estudiante, las librerías C y jonesy;
  `build_vm.sh`, `generar_manifiesto.py` y workflow que la construye, la arranca y la publica.
- **setup**: el manifiesto por defecto apunta a la versión de imagen compatible (`imagen-v0.1.0`), no a `latest`.
- **platform**: procesos hijos que mueren con construct (Job Objects en Windows, `PR_SET_PDEATHSIG` en
  Linux), apertura de artefactos y reproducción de `.wav` con las herramientas del Host, y rutas cortas
  8.3 en Windows.
- **vm**: sesión de VM persistente con apagado por inactividad, canal asyncio con token y
  `construct vm start|stop|status|exec`.
- **sync**: `construct sync [subir|bajar|artefactos|estado]` con Git por bundles, fusión de 3 vías y
  descarga de artefactos.
- **bridge**: `construct build`, `check`, `fix`, `run` (`--tetsuo`, `--aislado`, post-mortem de hal) y
  `test` sobre las herramientas del Guest.
- **telemetry**: muestras de `/proc` y `libconstruct_preload.so` convertidas en hallazgos (espera
  activa, deadlock, archivos sin `fclose`, memoria sin liberar) en `construct run`.
- **gdb**: cliente GDB/MI con GDB en el Guest o en el Host, y `construct dev gdb` (modo desarrollo).
- **doctor**: encadena `mother doctor --json` del perfil estudiante cuando la VM está corriendo.
- **bridge**: comandos y eventos inmutables (`core/events.py`) y el orquestador que los atiende para la
  interfaz.
- **ui**: `construct ui`, el IDE en Textual de cuatro cuadrantes: editor con gutter de hallazgos,
  depuración (F9–F11), memoria de bishop, visor de `.bmp`/`.wav`, hallazgos con «Explicar» por
  `yutani.ia`, consola interactiva, pruebas de treadstone, recursos y modales de hal, sync y kaneda.
- **ui**: keymap portable con alternativas, paleta de comandos y `[teclas]` en `project.toml`.
- **sync**: elegir la versión del Host o de la VM por archivo en un conflicto.
- **gdb**: depuración y fotos de bishop desde el orquestador.
- **platform**: modo crudo de la terminal en POSIX (`termios`, SIGWINCH) y Windows (`SetConsoleMode` con VT).
- **cli**: `construct jonesy`, jonesy en la VM con la terminal del Host en crudo, redimensionable, y la
  vuelta al Host de lo editado.
- **bridge**: suites de integración del perfil estudiante y de artefactos contra la VM real.
- **ci**: integración con KVM y arranque en TCG en Windows y macOS.
- **docs**: instalación por sistema en el README y la matriz manual de verificación.
- **vm-image**: el entorno de la cátedra (`INGCOM-UNRN-P1/entorno`, variante Linux) en la VM: comandos,
  bienvenida con `ayuda`, prompt `(p1)` y `.gdbinit`, con la configuración inicial de su `doctor --fix`.
- **cli**: `construct entrar [comando]`, la terminal de ese entorno en la VM, como `~/p1/entrar`.
- **sync**: al salir de `construct entrar` o de jonesy también vuelven los archivos de texto creados en la VM.
- **setup**: `construct setup --imagen CARPETA` instala una imagen construida con `build_vm.sh` sin
  bajarla ni armar un release.

- **gdb/ui**: memoria en vivo al depurar (Ola 42). La sesión de GDB del Guest carga el módulo de bishop
  (`bishop gdb-script`). En cada parada, la vista de memoria se actualiza sin cambiar de pestaña, con los
  bloques numerados por su línea, las fugas y los `malloc`/`free` desde la parada anterior. F12 sigue
  tomando la foto aparte.

### Corregido

- **bridge**: la entrada escrita mientras el programa compila ya no se pierde.
- **doctor**: el doctor de construct dentro de la VM no cuenta (construct corre en el Host).
- **vm-image**: mother instala el perfil estudiante con un manifiesto sin construct, que corre en el Host
  (y cuyo repo privado rompía el build), y jonesy se compila en aarch64 con Rust 1.88, porque el 1.85 de
  trixie no alcanza.

### Cambiado

- **vm-image**: el Guest pasa de Alpine a Debian: el gcc de Alpine (musl) no trae AddressSanitizer
  ni UBSan, que necesitan tetsuo y ripley.
