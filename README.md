# read-site-updates

A Python script that monitors websites and sends email notifications whenever they are updated.

## Prerequisites

- [uv](https://astral.sh) installed
- Python 3.12 or newer installed (will be installed by `uv`)
- An email account (with an app password for Gmail)

## Installation

1. **Clone the repository**:
    ```bash
    git clone https://github.com/Lihu0/read-site-updates.git
    cd read-site-updates
    ```

2. **Install dependencies**:
    ```bash
    uv sync
    ```

3. **Configure `.env`**: \
    Set the sender, Gmail app password, and recipient:
    ```dotenv
    SENDER_EMAIL=sender@example.com
    EMAIL_PASSWORD="abcd efgh ijkl mnop"
    RECIPIENT_EMAIL=recipient@example.com
    ```

4. **Create site handlers**: \
    Add your custom site handlers with the structure in [`handlers.py`](src/read_site_updates/handlers.py).

5. **Install Playwright**:
    ```bash
    uv run playwright install chromium
    ```

## Local Development

Run the package directly as a Python module:

```bash
uv run python -m read_site_updates
```

Run the test suite:

```bash
uv run pytest
```

Run Ruff:

```bash
uv run ruff check .
```

## Production Usage

### 1. Build the Application Binary

Compile the program with Nuitka.

On Linux/MacOS:
```bash
uv run python -m nuitka \
    --mode=standalone \
    --playwright-include-browser=chromium_headless_shell-1259 \
    --include-data-dir=src/read_site_updates/templates=read_site_updates/templates \
    --python-flag=-m \
    --output-dir=dist \
    src/read_site_updates
```

On Windows:
```powershell
uv run python -m nuitka `
    --mode=standalone `
    --playwright-include-browser=chromium_headless_shell-1259 `
    --include-data-dir="src\read_site_updates\templates=read_site_updates\templates" `
    --python-flag=-m `
    --output-dir=dist `
    "src\read_site_updates"
```

Copy its compiled output into a separate directory, with `.env` and `data/`.

### 2. Schedule the Task

Run the module periodically with a scheduler, such as Task Scheduler on Windows,
Cron on Linux, or a CI workflow.

## Licensing

This project is licensed under the MIT license. See [LICENSE](LICENSE) for more information.
