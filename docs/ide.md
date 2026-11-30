# El IDE: `construct ui`

```bash
construct ui
```

El IDE corre en tu terminal y tiene cuatro paneles:

- **Editor**, con los hallazgos marcados al costado de cada línea.
- **Memoria**, con la vista de `bishop`, los registros de la depuración y los `.bmp` y `.wav` que
  genera tu programa.
- **Hallazgos**, con «Explicar» por IA y el autofix de `gaff`.
- **Consola**, con la entrada del programa, las pruebas de `treadstone` y el consumo de recursos.

Si el programa se cae, `hal` explica por qué en una ventana.

## Atajos

| Acción | Atajo | Alternativa |
| :--- | :--- | :--- |
| Ejecutar o continuar la depuración | ++f5++ | ++ctrl+r++ |
| Ejecutar con `tetsuo` | ++shift+f5++ | paleta |
| Pruebas (`treadstone`) | ++f6++ | ++ctrl+t++ |
| Compilar (`daedalus`) | ++f7++ | ++ctrl+l++ |
| Auditar (`ripley`) | ++f8++ | ++ctrl+g++ |
| Breakpoint | ++f9++ | ++ctrl+b++ |
| Paso por encima (*step over*) | ++f10++ | ++ctrl+n++ |
| Paso adentro (*step into*) | ++f11++ | ++ctrl+o++ |
| Empezar la depuración | ++ctrl+f5++ | paleta |
| Terminar la depuración | ++ctrl+f2++ | paleta |
| Memoria con `bishop` en la línea del cursor | ++f12++ | paleta |
| Guardar, sincronizar y auditar | ++ctrl+s++ | — |
| Autofix de `gaff` | ++ctrl+period++ | ++alt+enter++ |
| Explicar el hallazgo (`yutani.ia`) | ++f1++ | paleta |
| Paleta de comandos (todas las acciones) | ++ctrl+p++ | — |

Si tu terminal no manda alguna tecla, usá la alternativa o la paleta. En macOS, ++f10++ y ++f11++
suelen estar tomadas por el sistema. También podés cambiar los atajos en la sección `[teclas]` de
[`project.toml`](configuracion.md).

## Depurar y ver la memoria

Con un breakpoint puesto (++f9++), empezá la depuración con ++ctrl+f5++ y avanzá con ++f10++ y
++f11++. En cada paso, `bishop` actualiza la vista de memoria desde la misma sesión de GDB, sin
volver a correr el programa. Se ve:

- la pila con sus variables;
- cada bloque del heap con su número y la línea que lo pidió;
- los punteros entre bloques;
- las fugas, que son los bloques a los que ya no apunta nadie;
- los `malloc` y `free` desde la parada anterior.

## «Explicar» con IA

«Explicar» (++f1++) usa la configuración común de `yutani.ia`, en `~/.config/p1/ia.toml`. Sin esa
configuración, usa un servidor local como `ollama`.
