# Changelog

## 0.7.0 (unreleased)

### Breaking changes

- Drop support for Python < 3.11 (`requires-python = ">=3.11"`).
- Packaging migrated from `setup.py`/setuptools to `pyproject.toml` +
  `uv_build`; the module now lives in `src/async_cast/` (imports unchanged).
- Removed unused `six` dependency.

### Added

- GitHub Actions CI matrix across Python 3.11–3.15 using `uv`.
- Expanded test suite (16 tests, 100% coverage) covering error propagation,
  invalid decorator usage, nested thread pools and metadata preservation.

### Changed

- README badge cleanup and PyPI version badge.
- `build.sh` rewritten to use `uv build` / `uv publish`.
