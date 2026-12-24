# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.0.0] - 2026-12-23

### Added

- Full type hints across the public API, enforced with mypy's `disallow_untyped_defs`.
- Unit tests for invalid input, comparisons, hashing, timestamp handling, and thread safety.
- uv, hatchling, ruff, coverage configuration, and pre-commit hooks.
- GitHub Actions workflows for tests, linting, pre-commit, CodeQL, and dependency auditing.
- Dependabot configuration for uv, GitHub Actions, and pre-commit.
- A PyPI trusted publishing workflow triggered by version tags.
- Coveralls coverage reporting.

### Changed

- Minimum supported Python version is now 3.11.
- Migrated from pipenv, setuptools, black, and pytest to uv, hatchling, ruff, mypy, and unittest.

### Fixed

- Encoded IDs containing characters outside the base32 alphabet now raise `InvalidXID` instead of decoding those characters as zero.
- Comparisons against non-`XID` values no longer raise `AttributeError`; equality returns `False` and ordering raises `TypeError`.
- The counter lock is now released safely if reading the next counter value raises.

### Security

- Invalid encoded characters are rejected instead of being silently mapped to zero.
- The hostname hash used for the machine ID explicitly sets `usedforsecurity=False`, so it works on FIPS-enabled systems.

[2.0.0]: https://github.com/alexferl/xid/compare/v1.0.0...v2.0.0
