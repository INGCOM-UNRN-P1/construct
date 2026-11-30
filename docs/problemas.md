# Problemas frecuentes

Empezá siempre por:

```bash
construct doctor
```

Cada línea en rojo trae el comando exacto para tu sistema. Si pedís ayuda, adjuntá la salida de
`construct doctor --json`.

## La imagen del Guest no está descargada o está incompleta

`doctor` muestra `imagen del Guest (…): no descargada` o `incompleta`.

```bash
construct setup             # si no está descargada
construct setup --forzar    # si está incompleta o dañada
```

Si la descarga se corta, la imagen anterior sigue activa: volvé a ejecutar el mismo comando.

## «La VM está en uso o ya hay una instalación en curso»

`construct setup` no cambia la imagen mientras la VM está prendida o mientras corre otra instalación.
Apagá la VM y volvé a intentar:

```bash
construct vm stop
construct setup
```

## La VM anda muy lenta

`doctor` muestra la aceleración en amarillo o en rojo: la VM está emulada (TCG).

=== "Windows"

    Activá la plataforma del hipervisor como administrador y reiniciá:

    ```powershell
    Enable-WindowsOptionalFeature -Online -FeatureName HypervisorPlatform
    ```

    Si sigue apagada, activá VT-x o AMD-V en el BIOS. No uses construct dentro de WSL.

=== "macOS"

    Hypervisor.framework viene con macOS 13 o posterior. Verificá que QEMU esté instalado con
    Homebrew (`brew install qemu`) y que no hayas forzado `accel = "tcg"` en `project.toml`.

=== "Linux"

    Si falta `/dev/kvm`, activá la virtualización en el BIOS. Si `doctor` habla de permisos, sumate
    al grupo `kvm` y volvé a iniciar sesión:

    ```bash
    sudo usermod -aG kvm "$USER"
    ```

Revisá también que `project.toml` no tenga una `arch` distinta de la de tu computadora: otra
arquitectura sólo se puede emular.

## No encuentra QEMU o Git

construct necesita QEMU 8.2 o posterior y Git 2.30 o posterior. Instalalos con los comandos de
[Instalación](instalacion.md#requisitos). Si QEMU está en una carpeta que no figura en el `PATH`,
indicá la ruta en `project.toml`:

```toml
[vm]
qemu = "C:/Program Files/qemu/qemu-system-x86_64.exe"
```

## Poco espacio en disco o poca memoria

La imagen y los discos de la VM necesitan al menos 2 GB libres. Liberá espacio o mové las carpetas
de construct a otro disco con [`CONSTRUCT_HOME`](instalacion.md#donde-guarda-sus-archivos).

Con menos de 4 GB de RAM, bajá la memoria de la VM en `project.toml`:

```toml
[vm]
memoria_mb = 768
```

## `construct sync` pide resolver conflictos

Un archivo cambió en tu carpeta y en la VM en las mismas líneas. Abrilo, quedate con la versión
correcta, borrá las marcas `<<<<<<<`, `=======` y `>>>>>>>`, y volvé a ejecutar `construct sync`.
Mirá el ejemplo en [la primera práctica](primera-practica.md#7-sincronizar-y-resolver-conflictos).

## Falta un archivo que generó el programa

Los `.bmp`, `.wav`, `.html`, `.mmd` y `reproducer.sh` que crea tu programa en la VM quedan en
`.construct/artefactos/`. Si una copia no llegó, traela de nuevo:

```bash
construct sync artefactos
```

## Una tecla del IDE no funciona

Algunas terminales no mandan todas las teclas. En macOS, ++f10++ y ++f11++ suelen estar tomadas
por el sistema. Usá la alternativa de la [tabla de atajos](ide.md#atajos), la paleta
(++ctrl+p++), o cambiá el atajo en `[teclas]`.

## La terminal quedó rara al salir de `jonesy` o de `construct entrar`

Si la VM se cayó en medio de la sesión, la terminal puede quedar sin eco o con colores raros.
Escribí `reset` y apretá ++enter++, aunque no veas lo que escribís. En Windows, cerrá la pestaña
y abrí otra.

## La VM no responde

```bash
construct vm status
construct vm stop
construct vm start
```

Si sigue sin responder, ejecutá `construct doctor` y adjuntá su salida y los registros de la
carpeta `logs` de construct cuando pidas ayuda.
