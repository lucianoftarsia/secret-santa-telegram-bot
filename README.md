# secret-santa-telegram-bot

Proyecto personal para hacer un sorteo de amigo invisible y comunicar las asignaciones por Telegram.

## Instalación

Instalá uv y usá Python 3.12 o posterior. Ejecutá estos comandos desde la raíz del repositorio. [Guía de instalación de uv](https://docs.astral.sh/uv/getting-started/installation/)

```sh
uv sync --locked
uv run amigo-invisible --help
```

La CLI por ahora muestra la ayuda. La lógica del sorteo y el envío están en la notebook local `amigoInvisible.ipynb`.

## Notebook

Para ejecutar `amigoInvisible.ipynb`, necesitás un archivo `.env` en la raíz del repositorio con esta variable. `.env` está en `.gitignore`.

| Variable | Para qué se usa |
| --- | --- |
| `TELEGRAM_BOT_TOKEN` | Token que entrega BotFather. La notebook lo usa para autenticar al bot al consultar actualizaciones (`getUpdates`) y enviar mensajes (`sendMessage`). |

Usá este formato y reemplazá el marcador por el token del bot.

```dotenv
TELEGRAM_BOT_TOKEN=<token_del_bot>
```

Después de sincronizar el entorno, abrí la notebook en VS Code, elegí `.venv/bin/python` como kernel y ejecutá las celdas desde la primera. [Guía de uv para notebooks en VS Code](https://docs.astral.sh/uv/guides/integration/jupyter/#using-jupyter-from-vs-code)

## Archivos locales del sorteo

`participantes.json` y `restricciones.json` van en la raíz del repositorio y están en `.gitignore`. Por ahora la notebook sigue usando los datos definidos en sus celdas.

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

Cuando se implemente la lectura, este archivo será opcional. En un primer sorteo sin historial se podrá omitir o usar un objeto vacío (`{}`).

## Desarrollo

```sh
uv run ruff check
uv run ruff format --check
```

Para agregar una dependencia, usá `uv add <paquete>`. Para herramientas de desarrollo, usá `uv add --dev <paquete>`. Ambos comandos actualizan `pyproject.toml` y `uv.lock`.

Cuando haya tests en `tests/`, vas a poder ejecutarlos con `uv run pytest`.
