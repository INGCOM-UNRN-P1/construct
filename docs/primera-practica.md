# Primera práctica

Este recorrido usa la línea de comandos. En [el IDE](ide.md) tenés las mismas acciones con atajos.

## 1. Crear la carpeta

```bash
mkdir hola && cd hola
```

Creá `hola.c` con tu editor:

```c
#include <stdio.h>

int main(void)
{
    char nombre[32];
    printf("¿Cómo te llamás? ");
    if (scanf("%31s", nombre) != 1)
    {
        return 1;
    }
    printf("Hola, %s\n", nombre);
    return 0;
}
```

## 2. Compilar

```bash
construct build
```

La primera vez arranca la VM, que puede tardar unos segundos. `daedalus` compila todos los `.c` de
la carpeta, salvo los `test_*.c`, con `-Wall -Wextra -Werror -pedantic -std=c11`. Los errores salen en
español y con la línea. El ejecutable se llama `programa`, o el nombre que pases con `-o`.

## 3. Auditar

```bash
construct check
construct fix                     # arreglos automáticos de estilo, de vuelta en tus archivos
```

`ripley` revisa el estilo (`gaff`), los antipatrones (`spunkmeyer`) y la seguridad (`kaneda`).
`construct fix` aplica en la VM lo que `gaff` sabe corregir solo y trae los cambios a tus archivos.

## 4. Ejecutar

```bash
construct run                     # compila y ejecuta, conectado a tu terminal
construct run -- uno dos          # con argumentos para el programa
construct run --tetsuo            # con AddressSanitizer y UBSan, explicados por tetsuo
construct run --aislado           # confinado por nostromo, con límites de tiempo y memoria
```

El programa lee y escribe en tu terminal, así que podés responderle a `scanf`. Si se cae con una
señal, `hal` explica por qué. Al terminar, construct avisa lo que vio la telemetría: espera activa,
posibles deadlocks, archivos sin `fclose` y memoria sin liberar, con su línea.

## 5. Probar

Las pruebas de `treadstone` van en `tests/test_*.c`:

```bash
construct test
```

## 6. Trabajar dentro de la VM

```bash
construct entrar                  # terminal del entorno de la cátedra, en la carpeta del proyecto
construct entrar ayuda            # un solo comando del entorno y volvés
construct jonesy hola.c           # jonesy, el IDE de terminal de la cátedra
```

`construct entrar` abre una terminal dentro de la VM con el
[entorno de la cátedra](https://github.com/INGCOM-UNRN-P1/entorno). Tenés la bienvenida con
`ayuda`, el prompt `(p1)`, sus comandos (`nuevo-proyecto`, `verificar`, `entregar`, `doctor`…) y el
`.gdbinit` de la cátedra. Con `exit` volvés. Lo que cambiaste o creaste allá se trae a tu carpeta:
los archivos de texto, sin lo compilado ni lo que ignora tu `.gitignore`.

Al salir de `jonesy`, lo que guardaste también vuelve a tus archivos.

!!! note "Sin red en la VM"
    Lo que necesita internet (`clonar`, `gh`, `update-env.sh`, `install-lib.sh` desde GitHub) se
    hace en tu computadora, no adentro de la VM.

## 7. Sincronizar y resolver conflictos

`build`, `check`, `test` y `run` suben tu código solos antes de correr. Para sincronizar a mano:

```bash
construct sync                    # baja, fusiona, sube y trae artefactos
construct sync estado             # qué falta subir, bajar o traer
```

Si un archivo cambió de los dos lados, construct hace una fusión de 3 vías. Cuando las dos versiones
tocan las mismas líneas, el archivo queda con marcas de conflicto:

```text
<<<<<<< ...
lo que tenías en tu carpeta
=======
lo que cambió en la VM
>>>>>>> ...
```

Editá el archivo, quedate con la versión correcta, borrá las marcas y volvé a ejecutar
`construct sync`. Mientras queden marcas, la sincronización te pide resolverlas primero.

Los archivos que genera tu programa en la VM (`.bmp`, `.wav`, `.html`, `.mmd` y `reproducer.sh`)
se copian a `.construct/artefactos/` dentro de tu proyecto. Para volver a traerlos:

```bash
construct sync artefactos
```

## 8. Apagar la VM

```bash
construct vm stop
```

No hace falta apagarla al terminar: si pasan 15 minutos sin que la use ningún comando, se apaga sola.
