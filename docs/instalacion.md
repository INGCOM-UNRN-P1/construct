# Instalación

Se hace una sola vez por computadora. Ninguno de los pasos instala compiladores ni herramientas de
la cátedra en tu sistema: todo eso vive en la VM.

## Requisitos

| | Windows 10/11 | macOS 13+ | Linux |
| :--- | :--- | :--- | :--- |
| Aceleración | Plataforma del hipervisor de Windows (WHPX) | Hypervisor.framework (HVF) | KVM |
| QEMU (8.2 o posterior) | `winget install --id SoftwareFreedomConservancy.QEMU -e` | `brew install qemu` | paquete `qemu-system-x86` (o `-arm` en ARM) |
| Git (2.30 o posterior) | `winget install --id Git.Git -e` | `xcode-select --install` | paquete `git` |

Además necesitás [uv](https://docs.astral.sh/uv/), al menos 2 GB libres en disco para la imagen y
los discos de la VM, y se recomiendan 4 GB de memoria RAM. En las Mac con Apple Silicon la VM usa
un Guest `aarch64` acelerado. En el resto de las computadoras usa un Guest `x86_64`.

## 1. Preparar el sistema

=== "Windows 10/11"

    1. Activá la plataforma del hipervisor en una PowerShell **como administrador** y reiniciá:

        ```powershell
        Enable-WindowsOptionalFeature -Online -FeatureName HypervisorPlatform
        ```

        Si después `construct doctor` dice que la virtualización está apagada, activá VT-x o AMD-V
        en el BIOS.

    2. Instalá QEMU, Git y uv en una PowerShell común:

        ```powershell
        winget install --id SoftwareFreedomConservancy.QEMU -e
        winget install --id Git.Git -e
        powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
        ```

    3. Cerrá y abrí la terminal. Conviene usar **Windows Terminal**.

=== "macOS 13+"

    ```bash
    xcode-select --install            # git
    brew install qemu                 # https://brew.sh si todavía no tenés Homebrew
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

    En las Mac con Apple Silicon la VM es `aarch64` y anda acelerada. No hace falta Rosetta.

=== "Linux"

    ```bash
    # Debian / Ubuntu
    sudo apt install qemu-system-x86 qemu-utils git          # en ARM: qemu-system-arm
    # Fedora
    sudo dnf install qemu-system-x86 qemu-img git
    # Arch
    sudo pacman -S qemu-system-x86 qemu-img git

    sudo usermod -aG kvm "$USER"      # y volvé a iniciar sesión: KVM sin sudo
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

!!! warning "WSL"
    No instales construct dentro de WSL: ahí la VM sólo se acelera con virtualización anidada.
    Instalalo directamente en Windows.

## 2. Instalar construct

En los tres sistemas:

```bash
uv tool install git+https://github.com/INGCOM-UNRN-P1/construct
construct setup                   # baja la imagen de la VM y te dice qué falta, con el comando exacto
construct doctor                  # todo en verde: listo
```

`construct setup` crea las carpetas de construct, revisa tu computadora y baja la imagen del Guest.
Verifica cada archivo con su SHA-256 antes de activarla. Si falta algo, te muestra el comando exacto
para instalarlo en tu sistema. Si la descarga se corta, la instalación anterior sigue funcionando y
podés volver a ejecutar el mismo comando.

`construct doctor` vuelve a revisar todo. Cuando está todo en verde, construct está listo.

## Actualizar

```bash
uv tool upgrade construct
construct vm stop                 # si cambió la imagen
construct setup
```

Si necesitás reinstalar la misma imagen, agregá `--forzar` a `construct setup`. En el siguiente
arranque, construct vuelve a preparar el disco del sistema y **conserva el disco de trabajo** con
tus proyectos.

## Qué imagen instala cada versión

Cada versión de construct instala una imagen fija del Guest. Para repetir una prueba del laboratorio
con la misma combinación, instalá esa revisión de construct y ejecutá `construct setup`:

| construct | Imagen del Guest | Protocolo |
| --- | --- | --- |
| 0.1.0 | [`imagen-v0.1.0`](https://github.com/INGCOM-UNRN-P1/construct/releases/tag/imagen-v0.1.0) | 1 |
| 2027-A.0 | [`imagen-v0.1.0`](https://github.com/INGCOM-UNRN-P1/construct/releases/tag/imagen-v0.1.0) | 1 |

Las notas de cada release indican la revisión de construct desde la que se construyó y se probó la
imagen.

## Dónde guarda sus archivos

construct usa las carpetas habituales de cada sistema para las imágenes, los discos de la VM, el
estado de la sesión, la caché y los registros. Con la variable `CONSTRUCT_HOME` podés reemplazarlas
por una sola carpeta, por ejemplo en un disco con más espacio:

=== "Windows (PowerShell)"

    ```powershell
    $env:CONSTRUCT_HOME = "D:\construct"
    construct setup
    ```

=== "macOS y Linux"

    ```bash
    export CONSTRUCT_HOME="$HOME/otra-carpeta/construct"
    construct setup
    ```

Tus proyectos no se guardan ahí: quedan en tu carpeta de trabajo de siempre.
