# 0001. Cada uno aloja su Lessoner, con Docker Compose y Tailscale

- **Estado:** aceptada
- **Fecha:** 2026-12-23
- **Issue:** [mic-lessoner#79](https://github.com/reinalx/mic-lessoner/issues/79)

Este documento recoge la decisión. Las piezas que describe se construyen en las demás tareas de la épica
[mic-lessoner#78](https://github.com/reinalx/mic-lessoner/issues/78).

## Contexto

- El código es público, pero Lessoner es una app personal: la usan su autor y, como mucho, unos pocos conocidos.
- Se usa sobre todo desde el móvil durante la clase, así que tiene que abrirse también fuera de casa.
- Guarda datos personales y no hace falta que nadie más llegue a ella: no se quiere publicar en internet.
- Hay un servidor propio donde alojarla, y quien quiera la suya debe poder instalarla sin saber de Docker.
- La dirección tiene que ser corta y fácil de recordar.

## Decisión

Cada uno aloja Lessoner en su propia máquina con **Docker Compose** y entra a través de **Tailscale**, una red privada
entre sus dispositivos (su *tailnet*). La app no se expone a internet.

### Imágenes

La CI de cada repo publica su imagen en GitHub Container Registry, pública y para Intel y ARM, en cada merge a `main`.
Instalar no exige clonar los repos ni compilar.

### Red

Docker Compose levanta PostgreSQL, el backend, la SPA y Tailscale. Tailscale va en su propio contenedor y entra en la
red como una máquina llamada `lessoner`, sea cual sea el servidor. No se publica ningún puerto en la máquina, salvo en
el modo de prueba sin Tailscale, que solo se abre en `http://localhost`.

### Dirección

Se escribe `http://lessoner`, que redirige a `https://lessoner.<tailnet>.ts.net`. La redirección es necesaria porque
Tailscale [solo emite certificados para el nombre completo][https], y la app necesita HTTPS para la cookie de sesión
(`Secure`) y para instalarse en el móvil.

### Mismo origen

La SPA y la API comparten dirección: el servidor web de la SPA reenvía `/api` al backend. Así la cookie de sesión
funciona con `SameSite=Lax` y no hace falta configurar CORS. En desarrollo ya es así, con el proxy de Vite.

### Actualizaciones

Se lanzan desde la propia máquina con `lessoner update`, que antes hace una copia de seguridad. No hay despliegue
automático: GitHub no necesita acceso a ningún servidor.

### Secretos

Se generan al instalar y se quedan en la máquina, en un fichero que solo puede leer su dueño. No están en los repos, en
las imágenes ni en GitHub.

## Consecuencias

A favor:

- La app y la base de datos no son accesibles desde internet, y los datos solo salen de la máquina si se configura una
  copia de seguridad externa.
- No hay que abrir puertos en el router, comprar un dominio ni renovar certificados a mano.
- Todas las instalaciones son iguales: la del autor es una más.

En contra:

- Cada persona necesita Tailscale en sus dispositivos y una cuenta. El plan gratuito admite
  [hasta 6 usuarios][precios].
- Si alguien accede porque se le ha compartido solo la máquina, sin invitarle al tailnet, tiene que usar
  [la dirección completa][magicdns].
- El nombre `lessoner.<tailnet>.ts.net` queda en los [registros públicos de certificados][https], aunque la app no sea
  accesible. No revela nada más, pero conviene no poner datos personales en el nombre de la máquina.
- La conexión de una máquina a Tailscale [caduca a los 180 días][caducidad] por defecto. En el servidor hay que
  desactivar esa caducidad; el instalador lo avisa.
- Las copias de seguridad y las actualizaciones son responsabilidad de quien aloja la app. Las tareas de la épica las
  dejan en un comando.
- Se depende de Tailscale para entrar desde fuera. Si algún día deja de encajar, solo cambia esa pieza: el resto del
  Docker Compose sigue igual.

Por comprobar en [mic-lessoner#177](https://github.com/reinalx/mic-lessoner/issues/177): que el contenedor de Tailscale
sirva a la vez HTTP, para la redirección, y HTTPS. Su documentación no lo deja claro.

## Alternativas descartadas

| Alternativa | Por qué no |
|---|---|
| VPS público con Caddy | Deja la app abierta a internet y obliga a protegerla y vigilarla. Suma un servidor de pago y un dominio, cuando ya hay uno propio. |
| Fly.io, Railway o Render | Los datos quedan en un tercero y la app, pensada para unas pocas personas, en una dirección pública. Cada instalación dependería de una cuenta y de las condiciones y precios de esa plataforma. |

[https]: https://tailscale.com/kb/1153/enabling-https
[magicdns]: https://tailscale.com/kb/1081/magicdns
[precios]: https://tailscale.com/pricing
[caducidad]: https://tailscale.com/kb/1028/key-expiry
