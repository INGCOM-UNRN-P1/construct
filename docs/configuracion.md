# Configuración

## `project.toml`

Es opcional y va en la carpeta del proyecto. Todos los valores tienen un valor por defecto:

```toml
[vm]
accel = "auto"      # auto | kvm | whpx | hvf | tcg
arch = "auto"       # auto | x86_64 | aarch64
memoria_mb = 1024
cpus = 2
qemu = ""           # ruta a qemu-system-* si no está en el PATH

[sync]
automatico = true

[dev]
habilitado = false

[teclas]            # cambiar atajos del IDE: acción = "tecla" o ["tecla", "alternativa"]
paso_dentro = ["f11", "ctrl+o"]
```

### `[vm]`

- `accel`: el acelerador de la VM. Con `auto`, construct usa WHPX en Windows, HVF en macOS y KVM en
  Linux. `tcg` es emulación pura: funciona en cualquier computadora, pero varias veces más lento.
- `arch`: la arquitectura del Guest. Con `auto` coincide con la de tu computadora, que es la única
  que se puede acelerar.
- `memoria_mb` y `cpus`: los recursos de la VM. Si tu computadora tiene menos de 4 GB de RAM, bajá
  `memoria_mb`, por ejemplo a `768`.
- `qemu`: la ruta a `qemu-system-x86_64` o `qemu-system-aarch64` si construct no lo encuentra.

### `[sync]`

- `automatico`: con `true`, `build`, `check`, `test` y `run` suben tu código a la VM antes de correr. Con `false`, lo subís vos con `construct sync`.

### `[dev]`

- `habilitado`: activa los comandos de `construct dev`. También se activa con `CONSTRUCT_DEV=1`.

### `[teclas]`

Cada acción del IDE se puede asignar a una tecla o a una tecla con su alternativa. Por ejemplo,
`paso_dentro = ["f11", "ctrl+o"]`.

## Variables de entorno

| Variable | Para qué sirve |
| :--- | :--- |
| `CONSTRUCT_HOME` | Reemplaza las carpetas de datos, estado, caché y registros por una sola. |
| `CONSTRUCT_MANIFIESTO` | Manifiesto de imágenes que usa `construct setup` por defecto. |
| `CONSTRUCT_DEV` | Con `1`, activa el modo desarrollo. |
| `http_proxy`, `https_proxy` | Se respetan para las descargas, nunca para `localhost`. |
