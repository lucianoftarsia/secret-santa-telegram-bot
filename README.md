# secret-santa-telegram-bot

Proyecto personal para hacer un sorteo de amigo invisible y comunicar las asignaciones por Telegram.

## Instalación

Instalá uv y usá Python 3.12 o posterior. Ejecutá estos comandos desde la raíz del repositorio. [Guía de instalación de uv](https://docs.astral.sh/uv/getting-started/installation/)

```sh
uv sync --locked
uv run amigo-invisible --help
```

## Comandos

| Comando | Qué hace |
| --- | --- |
| `uv run amigo-invisible listar-chats` | Consulta Telegram y muestra el nombre y `chatID` de cada chat privado encontrado en las actualizaciones pendientes. |
| `uv run amigo-invisible probar-envio` | Manda un mensaje de prueba a todos los participantes para comprobar que puedan recibirlo. |
| `uv run amigo-invisible sortear` | Hace el sorteo con las restricciones disponibles, lo valida, guarda `resultados.json` y envía a cada participante su asignación. |
| `uv run amigo-invisible validar-resultado [archivo]` | Indica por consola si el resultado cumple las reglas y las restricciones actuales, sin mostrar asignaciones ni contactar a Telegram. Si omitís el archivo, usa `resultados.json`. Devuelve `0` si es válido y `1` si falla la validación. |

`sortear` guarda `resultados.json` antes del primer envío y sigue intentando los demás si algún mensaje falla. El archivo guarda las asignaciones del sorteo. Al volver a ejecutar `sortear`, el comando valida y reenvía esas mismas asignaciones a todos. Quienes ya recibieron su mensaje pueden recibirlo otra vez porque el comando no guarda el estado de entrega de cada persona. Ambos comandos de envío indican cuántos mensajes confirmó Telegram e informan los envíos que quedaron sin confirmar.

Para incorporar a alguien, pedile que abra el bot de Telegram y pulse **Iniciar**. Después ejecutá `listar-chats`, verificá su nombre y agregá su `chatID` a `participantes.json`. La consulta revisa un lote de hasta 100 actualizaciones pendientes sin marcarlas como procesadas. Telegram las conserva hasta 24 horas. [Telegram Bot API](https://core.telegram.org/bots/api#getupdates)

## Token de Telegram

Los comandos que se conectan a Telegram usan esta variable. Configurala en un archivo `.env` en la raíz del repositorio. `.env` está en `.gitignore`.

| Variable | Para qué se usa |
| --- | --- |
| `TELEGRAM_BOT_TOKEN` | Token que entrega BotFather. La CLI lo usa para consultar actualizaciones y enviar mensajes. |

Usá este formato y reemplazá el marcador por el token del bot.

```dotenv
TELEGRAM_BOT_TOKEN=<token_del_bot>
```

## Archivos locales del sorteo

`participantes.json`, `restricciones.json` y `resultados.json` van en la raíz del repositorio y están en `.gitignore`.

### `participantes.json`

Es una lista JSON. Cada elemento tiene un `nombre` único y un `chatID` que identifica el chat de Telegram al que se enviará la asignación. Ambos campos son cadenas de texto.

```json
[
  {"nombre": "Ana", "chatID": "123456789"},
  {"nombre": "Bruno", "chatID": "234567890"},
  {"nombre": "Clara", "chatID": "345678901"}
]
```

### `restricciones.json`

Es un objeto JSON cuyas claves son los nombres de quienes regalan y cuyos valores son los nombres de las personas a quienes les regalaron el año anterior. Los nombres deben coincidir exactamente con los de `participantes.json`. En este ejemplo, Ana no puede volver a regalarle a Bruno.

```json
{
  "Ana": "Bruno"
}
```

En un primer sorteo sin historial, podés omitir este archivo o usar un objeto vacío (`{}`).

### `resultados.json`

Guarda el sorteo actual en el mismo formato que `restricciones.json`, con una asignación por participante. Las restricciones del año anterior se conservan al guardar el resultado.

Cuando quieras usar el resultado actual como restricción para el año siguiente, ejecutá este script desde la raíz del repositorio.

```sh
uv run python -m secret_santa_telegram_bot.rollover
```

El script valida `resultados.json` y lo renombra a `restricciones.json` en una sola operación que reemplaza las restricciones anteriores. Si falta el resultado o es inválido, las restricciones existentes se conservan.

## Desarrollo

```sh
uv run ruff check
uv run ruff format --check
uv run pytest
```

Para agregar una dependencia, usá `uv add <paquete>`. Para herramientas de desarrollo, usá `uv add --dev <paquete>`. Ambos comandos actualizan `pyproject.toml` y `uv.lock`.

Los tests de `tests/` usan archivos temporales y respuestas simuladas de Telegram.
