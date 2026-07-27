# Changelog

## 0.1.1 - 2026-07-28

- Keep background jobs alive until their Qt worker thread has completely
  finished, preventing delayed startup or shutdown crashes.

## 0.1.0 - 2026-07-27

- Added a native Qt 6/KDE service overview for system and user scopes.
- Added search and state filtering across loaded and installed services.
- Added familiar Start, Stop, Restart, Enable, and Disable actions.
- Added explicit confirmation for disruptive or startup-changing actions.
- Added shell-free systemctl execution with scope, action, and unit validation.
- Added visible progress, error reporting, and terminal command teaching.
- Added documentation, installation scripts, and automated tests.
