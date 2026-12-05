# CloudForge

**Cloud storage · read-only audit**

Independent open-source desktop application. Not affiliated with the upstream projects.

## Run

Python 3.11+ with Tkinter. On Linux install python3-tk if necessary.

```bash
python app.py
python app.py --list
```

CLI: `python app.py --tool TOOL --options '{"field":"value"}'` (shell quoting varies).

## Dependencies

rclone on PATH; create your remotes yourself via rclone config.

## Scope

6 operations. No cloud deletion or actual sync. Dry-run only. Recursive listing capped in report size; hashes depend on backend.

The application uses locally installed command-line programs rather than bundling them. Commands run without a shell. Review outputs before sharing; logs may contain private data. This is an early release, not full parity with upstream tools.

## Tests

`python -m pip install pytest` then `python -m pytest -q`.

MIT license.
