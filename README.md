# I. Windows setup
## 1. Install make:
```
winget install ezwinports.make
`where make`
make --version
```

# II. Install Python + FastApi
## 1. Install uv
- With Ubuntu: `curl -Ls https://astral.sh/uv/install.sh | sh`
- With MacOS: `brew install uv`
- With Window: Use PowerShell `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`
- Restart VSCode
- Check uv: `uv --version`
- Check python list: `uv python list`
- Update: `uv self update`

## 2. Init project fastapi with uv
- Create file "./python-version" with content: 3.12
- `uv init` hoặc `uv init --no-package forex-ai`
- `uv venv`
- `uv add "fastapi[standard]"`
- `uv add --dev pytest ruff pyright`
- `uv pip list`
- `uv pip tree`
- `uv run uvicorn --version`
- `uv remove bcrypt`
- `uv tree`

## 3. Clone project
```bash
git clone ...
cd project
uv sync --reinstall --frozen
```

## 4. Run project
- `uv run fastapi dev`
- `uv run fastapi dev app/main.py`

## 5. Windows - Run auto activate
- `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser`
- PowerShell: `.venv\Scripts\Activate.ps1`
- CMD: `.venv\Scripts\activate.bat`

## 6. Config Postgres with alembic
### a. Setup
- `uv add alembic`
- `alembic init alembic`

### b. Sửa ./alembic/env.py
```bash
from dotenv import load_dotenv

x_args = context.get_x_argument(as_dictionary=True)
env_file = x_args.get("env_file", ".env").strip()
load_dotenv(env_file)

from app.postgres.postgres_config import postgres_settings  # noqa: E402
from app.postgres.postgres_entity import PostgresEntity  # noqa: E402

target_metadata = PostgresEntity.metadata
config.set_main_option("sqlalchemy.url", postgres_settings.sqlalchemy_uri_migration)

from app.postgres.entities.user_entity import UserEntity  # type: ignore # noqa
from app.postgres.entities.setting_entity import SettingEntity  # type: ignore # noqa
```

### c. Run migrate generate
- Use make with env
  `make alembic-dev ARGS="revision --autogenerate -m 'demo_version'"`
  `make alembic-dev ARGS="upgrade head"`
- Generate
  `alembic revision --autogenerate -m "demo_version"`
- Get SQL
  `alembic upgrade head --sql`
- Run
  `alembic upgrade head`
- Rollback
  `alembic downgrade -1`
