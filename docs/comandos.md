# Comandos

La ayuda de cada comando está en `construct <comando> -h`. Los comandos que trabajan sobre un
proyecto se ejecutan en la carpeta del trabajo práctico. La VM arranca sola si hace falta.

| Comando | Para qué sirve | Atajo en el IDE |
| :--- | :--- | :--- |
| [`construct setup`](#construct-setup) | Prepara el Host y baja la imagen del Guest. | — |
| [`construct doctor`](#construct-doctor) | Revisa el Host y, con la VM arriba, las herramientas de adentro. | — |
| [`construct ui`](#construct-ui) | Abre el IDE en la terminal. | — |
| [`construct build`](#construct-build) | Compila con `daedalus`. | ++f7++ |
| [`construct check`](#construct-check) | Audita con `ripley`. | ++f8++ |
| [`construct fix`](#construct-fix) | Aplica los arreglos automáticos de `gaff`. | ++ctrl+period++ |
| [`construct run`](#construct-run) | Ejecuta el programa en la VM. | ++f5++ |
| [`construct test`](#construct-test) | Corre las pruebas de `treadstone`. | ++f6++ |
| [`construct jonesy`](#construct-jonesy) | Abre `jonesy` dentro de la VM. | — |
| [`construct entrar`](#construct-entrar) | Abre la terminal del entorno de la cátedra en la VM. | — |
| [`construct sync`](#construct-sync) | Sincroniza tu carpeta con la VM. | ++ctrl+s++ |
| [`construct vm`](#construct-vm) | Arranca, apaga o consulta la VM. | — |
| [`construct dev`](#construct-dev) | Modo desarrollo: GDB del Host contra la VM. | — |

`construct -v` muestra la versión y `construct --install-completion` instala el autocompletado para
tu terminal.

## `construct setup`

Prepara el Host: crea las carpetas, diagnostica la computadora con instrucciones y baja la imagen
del Guest verificando su SHA-256.

```bash
construct setup             # imagen por defecto de esta versión de construct
construct setup --forzar    # vuelve a bajar la imagen aunque ya esté instalada
construct setup --sin-imagen # sólo prepara las carpetas y diagnostica el Host
construct setup --manifiesto RUTA # usa otro manifiesto de imágenes (URL o archivo local); corto: -m
construct setup --imagen CARPETA  # instala una imagen construida en tu máquina, sin bajar nada; corto: -i
construct setup --json      # resultado en JSON con schema_version
```

Si la VM está prendida, apagala con `construct vm stop` antes de cambiar la imagen.

## `construct doctor`

Revisa el sistema, la arquitectura, la aceleración, la imagen, QEMU, `qemu-img`, Git, el espacio en
disco y la memoria. Con la VM prendida, también corre `mother doctor` adentro. Cada problema trae
la indicación para resolverlo.

```bash
construct doctor            # informe para leer
construct doctor --json     # el mismo informe en JSON (con schema_version y ok)
construct doctor --dev      # además, lo que necesita el modo desarrollo (GDB del Host)
```

## `construct ui`

Abre [el IDE en la terminal](ide.md), con editor, hallazgos, memoria, consola y pruebas.

## `construct build`

```bash
construct build [fuentes...] [-o|--output NOMBRE] [--json]
```

Compila con `daedalus` en la VM, con `-Wall -Wextra -Werror -pedantic -std=c11` y los errores en
español. Sin fuentes, compila todos los `.c` del proyecto salvo los `test_*.c`. El ejecutable se
llama `programa`, o el nombre que pases con `-o` (`--output`).

## `construct check`

```bash
construct check [objetivo] [--json]
```

Audita con `ripley` el archivo o la carpeta indicados (por defecto, `.`): estilo (`gaff`),
antipatrones (`spunkmeyer`) y seguridad (`kaneda`).

## `construct fix`

```bash
construct fix [rutas...]
```

Aplica en la VM los arreglos automáticos de `gaff` y los trae a tus archivos. Sin rutas, corrige
todos los `.c` y `.h`.

## `construct run`

```bash
construct run [binario] [-- argumentos...]
construct run --tetsuo
construct run --aislado
```

Sin binario, compila el proyecto y lo ejecuta conectado a tu terminal. Si el programa falla con una
señal, `hal` explica por qué. Al terminar, construct informa lo que vio la telemetría: espera
activa, posibles deadlocks, archivos sin `fclose` y memoria sin liberar.

- `--tetsuo` ejecuta con AddressSanitizer y UBSan, y `tetsuo` explica los errores.
- `--aislado` ejecuta confinado por `nostromo`, con límites de tiempo y memoria.

## `construct test`

```bash
construct test [--json]
```

Compila tu código con las pruebas de `treadstone` de `tests/test_*.c` y las corre.

## `construct jonesy`

```bash
construct jonesy [argumentos...]
```

Conecta tu terminal directo con `jonesy` en la VM, con colores, mouse y el tamaño de la ventana. Al
salir, lo que guardaste vuelve a tus archivos. En Windows necesita Windows Terminal o la consola de
Windows 10 1809 en adelante.

## `construct entrar`

```bash
construct entrar            # terminal interactiva; salís con exit
construct entrar COMANDO    # un solo comando del entorno, por ejemplo: construct entrar ayuda
```

Abre la terminal del [entorno de la cátedra](https://github.com/INGCOM-UNRN-P1/entorno) dentro de
la VM, en la carpeta de tu proyecto, como `~/p1/entrar`. Lo que cambiaste o creaste allá se trae a
tu carpeta: los archivos de texto, sin lo compilado ni lo que ignora tu `.gitignore`.

## `construct sync`

```bash
construct sync              # baja, fusiona, sube y trae artefactos
construct sync subir        # sólo manda tus cambios a la VM
construct sync bajar        # sólo trae los cambios de la VM, con fusión de 3 vías
construct sync artefactos   # sólo trae los archivos generados (.bmp, .wav, …)
construct sync estado       # qué falta subir, bajar o traer
construct sync estado --json
```

`construct sync` es el único que mueve archivos entre tu carpeta y la VM. Usa un repositorio
interno en `.construct/git` que no toca tu propio repositorio, respeta tu `.gitignore` y funciona
aunque no uses Git. Los artefactos quedan en `.construct/artefactos/`. Para resolver conflictos,
mirá [la primera práctica](primera-practica.md#7-sincronizar-y-resolver-conflictos).

## `construct vm`

```bash
construct vm start          # arranca la VM y deja la sesión lista
construct vm stop           # la apaga de forma ordenada
construct vm status         # si está corriendo y con qué acelerador
construct vm status --json
construct vm exec -- CMD    # un comando dentro de la VM, para diagnóstico
construct vm exec --root -- CMD
construct vm exec --cwd /workspace -- CMD
```

## `construct dev`

Disponible con el modo desarrollo (`[dev] habilitado = true` en `project.toml` o `CONSTRUCT_DEV=1`).

```bash
construct dev gdb [binario] # GDB del Host contra un gdbserver del Guest
construct dev gdbserver     # el puente que usa: target remote | construct dev gdbserver …
```

`construct dev gdb` usa el sysroot de la VM y las rutas de tus fuentes. Verificá lo que necesita con
`construct doctor --dev`.

## Salida JSON

Con `--json`, `doctor`, `build`, `check`, `test`, `sync`, `setup` y `vm status` emiten el resultado como JSON por
la salida estándar, para usarlo desde scripts, `ripley` o `dredd`. El de `doctor --json` lleva
`schema_version` y `ok`.

## Códigos de salida

| Código | Significado |
| :--- | :--- |
| `0` | Terminó bien. En `doctor`, está todo lo requerido. |
| `1` | El comando encontró problemas (hallazgos, pruebas que fallan, un umbral que no se alcanza) o un dato no se pudo usar (un archivo ilegible, un formato inválido). |
| `2` | Error de uso: comando, opción o argumento inválido. |
