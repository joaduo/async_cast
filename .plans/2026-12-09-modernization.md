# Plan: Modernización de `async_cast`

Fecha: 2026-12-09
Estado: implementado (5 commits en main, tag v0.7.0 local sin push;
publicación a PyPI pendiente — la hará el usuario manualmente)

Renovación completa del proyecto: migrar packaging a `pyproject.toml` + `uv`,
subir el Python mínimo a 3.11, actualizar el CI de GitHub Actions (y el badge
del README), ampliar la cobertura de tests y preparar el release a PyPI.

## Estado actual (hallazgos)

- `async_cast.py`: módulo único de ~187 líneas. Sin dependencias reales.
- `setup.py` (setuptools) + `build.sh` (pandoc README.md → RST, `setup.py sdist`, twine).
- `install_requires=['six']` en `setup.py`, pero **`six` no se importa en ninguna parte**
  → dependencia muerta, eliminar.
- `pytest.ini` mínimo; no existe `tox.ini` (la config de pytest pasará a `pyproject.toml`).
- Tests: 4 archivos en `tests/` (`test_basic`, `test_async_thread`, `test_wraps`,
  `test_direct_casting`). Cubren el happy path; faltan tests de errores y edge cases.
- CI: `.github/workflows/tests.yml` existe pero usa `actions/checkout@v2` (anticuado)
  y el Python del runner sin matrix. Último commit: 2025-08-13.
- Badge del README (línea 3) apunta a `tests.yml/badge.svg` — la URL es correcta;
  probablemente no se ve porque el workflow no corre/falla desde hace tiempo o nunca
  corrió en verde sobre `main`. Se verificará tras actualizar el workflow.
- Última versión en PyPI y en el repo: `0.6.2`. Nombre PyPI: `async-cast`
  (con guion); módulo importable: `async_cast`.
- **Restricción de `uv_build`**: no soporta módulos de archivo único; requiere un
  paquete con `__init__.py`. Hay que reestructurar `async_cast.py` →
  `src/async_cast/__init__.py` (src-layout, default de uv_build). Los imports
  `from async_cast import ...` no cambian para los usuarios.

## Decisiones tomadas

- Python mínimo: **>= 3.11** (classifiers hasta 3.15).
- Backend de build: **`uv_build`**.
- Alcance: incluir **release a PyPI** y dejar `build.sh` actualizado con uv.

## Fase 1 — Packaging con uv

- [ ] Crear `pyproject.toml`:

```toml
[build-system]
requires = ["uv_build>=0.9,<0.14"]
build-backend = "uv_build"

[project]
name = "async-cast"
version = "0.7.0"
description = "Cast an async function to blocking function and viceversa. Also use threads pools if needed."
readme = "README.md"
requires-python = ">=3.11"
license = "MIT"   # SPDX (PEP 639); si uv_build lo rechaza: license = {text = "MIT"}
authors = [{name = "Joaquin Duo", email = "joaduo@gmail.com"}]
keywords = ["asyncio", "async", "sync", "casting", "threads"]
classifiers = [
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
    "Programming Language :: Python :: 3.13",
    "Programming Language :: Python :: 3.14",
    "Programming Language :: Python :: 3.15",
    "Operating System :: OS Independent",
    "License :: OSI Approved :: MIT License",
]

[dependency-groups]
dev = [
    "pytest>=8",
    "pytest-cov",
]

[tool.pytest.ini_options]
python_files = ["test_*.py"]
testpaths = ["tests"]
```

  - `module-name`/`module-root` no hacen falta si se usa `src/async_cast/__init__.py`
    (uv_build infiere `async_cast` desde `async-cast`).
  - Verificar versión de `uv_build` publicada compatible con uv 0.13.5 instalado.

- [ ] Reestructurar: mover `async_cast.py` → `src/async_cast/__init__.py`
      (contenido igual; se puede dividir luego en submódulos si se quiere, no es
      obligatorio). Borrar `async_cast.py` de la raíz.
- [ ] `uv lock` y commitear `uv.lock`.
- [ ] Eliminar `setup.py`, `pytest.ini` y la dependencia `six`.
- [ ] El `LICENSE` se mantiene en raíz; verificar que el wheel lo incluye
      (uv_build incluye archivos declarados en `[tool.uv.build-backend] data` o por
      convención — comprobar contenido del sdist/wheel con `uv build`).

## Fase 2 — Tests

- [ ] Modernizar los 4 tests existentes: quitar `print` de debug (o usar `capsys`),
      mantener `asyncio.run(...)` dentro de tests sync (sin necesidad de
      pytest-asyncio).
- [ ] Nuevo `tests/test_errors.py`:
  - [ ] Excepciones propagadas por `.blocking()`, `.async_()` y `.async_thread()`.
  - [ ] `async_thread` fuera de `with thread_pool(...)` → `AssertionError`.
  - [ ] `thread_pool` anidados: el pool interno es el que se usa (stack).
  - [ ] Decoradores mal aplicados: `also_async` sobre coroutine, `also_blocking`
        sobre función sync, `to_async` sobre coroutine → `AssertionError`.
  - [ ] `to_blocking` / `.blocking()` dentro de un loop corriendo → `RuntimeError`
        (limitación conocida de `asyncio.run`; documentar, no "arreglar").
- [ ] Nuevo `tests/test_metadata.py` (o ampliar `test_wraps.py`): `__name__`,
      `__doc__`, `__wrapped__` preservados por `functools.wraps`.
- [ ] Opcional: test de concurrencia real (N tasks en `thread_pool` tardan ~1x el
      tiempo de una, no Nx; mantener umbrales laxos para evitar flakes).
- [ ] Correr con `uv run pytest -v` y `uv run --python 3.15 pytest` (y 3.11).

## Fase 3 — CI GitHub Actions + badge

- [ ] Reescribir `.github/workflows/tests.yml`:

```yaml
name: tests
on:
  push:
    branches: [main]
  pull_request:
  workflow_dispatch:

jobs:
  tests:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python: ["3.11", "3.12", "3.13", "3.14", "3.15"]
    steps:
      - uses: actions/checkout@v4        # revisar última versión estable
      - uses: astral-sh/setup-uv@v5       # revisar última versión estable
      - run: uv python install ${{ matrix.python }}
      - run: uv sync --locked --python ${{ matrix.python }}
      - run: uv run pytest -v
```

- [ ] Agregar `name: tests` al workflow (mejora el badge/UX).
- [ ] Push y verificar: (a) el workflow corre en verde, (b) el badge del README
      vuelve a mostrarse. Si sigue sin verse, revisar la pestaña Actions del repo
      (posible fallo silencioso o badge solo visible con runs recientes).
- [ ] Opcional: badge de versión de PyPI en README
      (`https://img.shields.io/pypi/v/async-cast`).

## Fase 4 — Docs y limpieza

- [ ] README:
  - [ ] "works on python 3.7 and up" → "Python 3.11 and up".
  - [ ] Instalación: mantener `pip install -U async-cast`; mencionar `uv add async-cast`.
  - [ ] Documentar limitación: `.blocking()`/`to_blocking` no pueden llamarse desde
        dentro de un event loop corriendo en el mismo thread (`asyncio.run` lo prohíbe).
  - [ ] Nota de que el paquete ahora es `src/async_cast` (sin cambio para usuarios).
- [ ] Reescribir `build.sh` (sin pandoc ni `setup.py sdist`):

```bash
#!/bin/bash
set -euo pipefail
uv build
uvx twine check dist/*
echo "Upload with: uv publish dist/*   (requiere UV_PUBLISH_TOKEN o trusted publishing)"
```

- [ ] Crear `CHANGELOG.md` con entrada `0.7.0` (breaking: drop Python < 3.11,
      nuevo packaging, sin `six`).
- [ ] Revisar `.gitignore` (ya cubre `.venv`? añadir si falta; quitar `.tox/` si se
      quiere, es inofensivo dejarlo).

## Fase 5 — Release

- [ ] `uv build` → verificar `dist/` (wheel contiene `async_cast/__init__.py`,
      metadata correcta, `requires_python >=3.11`, sin `six`).
- [ ] Probar instalación del wheel en venv limpio con Python 3.15:
      `uv venv /tmp/test-venv --python 3.15 && uv pip install --python /tmp/test-venv dist/*.whl`
      y `python -c "import async_cast"`.
- [ ] Commit + tag `v0.7.0`.
- [ ] Publicar: `uv publish dist/*` (configurar token `UV_PUBLISH_TOKEN` o
      *trusted publishing* en PyPI vía GitHub Actions — recomendado para no
      manejar tokens; si se hace trusted publishing, añadir job `publish` al
      workflow en tags `v*`).
- [ ] Verificar badge de CI verde y versión nueva en PyPI.

## Riesgos / notas

- `uv_build` no soporta `async_cast.py` de archivo único → la reestructura a
  paquete es obligatoria (Fase 1). Alternativa si se quisiera evitar: hatchling,
  pero se decidió uv_build.
- `requires-python >=3.11` rompe usuarios en Python viejo — intencional.
- `.blocking()` dentro de un loop corriendo falla con `RuntimeError` —
  comportamiento preexistente; se documenta, no se cambia en este revamp.
- `inspect.iscoroutinefunction` no detecta `functools.partial` de coroutines en
  algunos casos edge — evaluar en tests; no bloquea el plan.
- `six` se elimina: confirmado que no hay `import six` en el código.

## Verificación final

- [ ] `uv lock && uv sync` limpio.
- [ ] `uv run pytest -v` verde en 3.11 y 3.15.
- [ ] `uv build` produce sdist + wheel correctos.
- [ ] CI verde en GitHub con matrix 3.11–3.15; badge visible en README.
- [ ] `async-cast 0.7.0` publicado en PyPI.
