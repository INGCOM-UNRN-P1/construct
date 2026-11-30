# construct

construct es el IDE pedagógico de Programación 1 (UNRN Sede Andina). Corre las herramientas del
perfil `estudiante` (`daedalus`, `ripley`, `nostromo`, `tetsuo`, `hal`, `bishop`, `treadstone` y el
resto) dentro de una máquina virtual Debian acelerada por hardware. Así tenés el mismo entorno en
Windows, macOS y Linux, y no tenés que instalar compiladores ni herramientas de la cátedra en tu
computadora.

## Cómo funciona

Tu código queda en una carpeta común de tu computadora (el **Host**), y lo editás con lo que
quieras. Cuando compilás, auditás o ejecutás, construct sincroniza la carpeta con la máquina virtual
(el **Guest**), corre la herramienta adentro y te muestra el resultado en tu terminal, con los
errores en español.

```text
tu carpeta (Host)  ──construct sync──▶  /workspace en la VM (Guest)
                                          daedalus · ripley · tetsuo · hal · bishop · treadstone
tu terminal        ◀──── resultado ────┘
```

La VM arranca sola la primera vez que la necesitás y queda prendida un rato para que los comandos
siguientes respondan rápido. La VM no tiene red: lo que necesite internet se hace en tu computadora.

## Por dónde empezar

1. [Instalá construct](instalacion.md) y dejá `construct doctor` en verde.
2. Seguí [la primera práctica](primera-practica.md) de punta a punta.
3. Usá la [referencia de comandos](comandos.md) o [el IDE en la terminal](ide.md) en el día a día.
4. Si algo falla, mirá los [problemas frecuentes](problemas.md).

!!! info "Estado"
    La línea de comandos, el IDE en la terminal (`construct ui`) y `construct jonesy` están
    verificados en Linux con KVM y, con emulación, en Windows y macOS. La verificación con
    aceleración en los equipos de la cátedra se registra en la
    [matriz manual](matriz_manual.md).
