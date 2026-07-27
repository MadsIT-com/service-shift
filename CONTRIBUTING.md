# Contributing

ServiceShift is intentionally small. During private testing, keep changes
focused on a dependable services.msc-style landing point for Debian systemd.

Before submitting a change:

1. Run `python3 -m unittest discover -s tests -v`.
2. Run `python3 -m py_compile service-shift`.
3. Run `shellcheck install.sh uninstall.sh`.
4. Run `desktop-file-validate` against the installed launcher.
5. Confirm no machine-specific service data, logs, credentials, or test secrets
   entered the repository.
6. Keep systemctl actions allowlisted, shell-free, and subject to PolicyKit.

Systemd must remain the service engine. New privilege-elevation or service-file
editing code is outside the private preview's scope.
