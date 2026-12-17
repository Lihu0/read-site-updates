## Local Development

Install Playwright:

```bash
uv run playwright install chromium 
```

Run the file as a Python module:

```bash
uv run -m read_site_updates
```

## Building

Build the program with Nuitka:

```bash
uv run python -m nuitka \
  --mode=standalone \
  --playwright-include-browser=chromium_headless_shell-1259 \
  --include-data-dir=src/read_site_updates/templates=read_site_updates/templates \
  --python-flag=-m \
  --output-dir=dist \
  src/read_site_updates
```

Then, execute the generated executable.
