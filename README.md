## Local Development

Run the file as a Python module:

```bash
uv run -m read_site_updates
```

## Building

Build the program with Nuitka:

```bash
uv run nuitka \
--mode=standalone \
--python-flag=-m \
--output-dir=dist \
src/read_site_updates
```

Then, execute the generated executable.
