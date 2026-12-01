# SmartSignal – Windows Installation and Operation Guide

## 1. Prerequisites

- Windows 10 or later.
- Python 3.11 or a compatible version.
- Git.
- SSI FastConnect credentials for authenticated data operations.

## 2. Clone the Repository

```powershell
git clone https://github.com/huong050406/SmartSignal.git
cd SmartSignal
```

## 3. Create a Virtual Environment

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks virtual-environment activation, call the interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 4. Configure SSI Credentials

Create a local environment file:

```powershell
Copy-Item .env.example .env
```

The project uses these SSI configuration names in its data-access scripts:

```text
SSI_API_KEY=your_api_key
SSI_API_SECRET=your_api_secret
SSI_BASE_URL=https://api.ssi.com.vn
```

Replace the placeholders with credentials issued to you by SSI.

Never commit `.env` or share its contents.

## 5. Prepare Local Data

The public source repository does not include the private SQLite database.

A fresh installation therefore needs its own local database and historical market data before database-dependent modules can display project results.

The project uses SQLite. The current preview application expects its local data under:

```text
phase25_preview/data/
```

Do not copy private credentials or database backups into the public repository.

The exact initial data preparation procedure depends on the available SSI access and the local database state. Review the relevant project scripts before running data-writing commands.

## 6. Launch the Current Application

Run from the repository root:

```powershell
python -m streamlit run phase25_preview/preview_entry.py --server.port 8504
```

If the virtual environment is not activated:

```powershell
.\.venv\Scripts\python.exe -m streamlit run phase25_preview/preview_entry.py --server.port 8504
```

Open the application:

```text
http://localhost:8504
```

The current preview entry point is:

```text
phase25_preview/preview_entry.py
```

It loads:

```text
phase25_preview/scripts/smart_radar_app.py
```

Do not substitute an older application entry point without checking the intended project version.

## 7. Daily Pipeline

The daily pipeline is located under:

```text
phase25_preview/scripts/daily_pipeline.py
```

Run the commands from the `phase25_preview` directory.

Inspect status:

```powershell
cd phase25_preview
python -m scripts.daily_pipeline --status
```

Apply the daily workflow:

```powershell
python -m scripts.daily_pipeline --apply
```

Rebuild downstream analysis:

```powershell
python -m scripts.daily_pipeline --rebuild
```

### Important

- Start with `--status` when inspecting an existing environment.
- `--apply` and `--rebuild` may write to the local database.
- Ensure the required modules and database are present.
- Preserve a database backup before important changes.
- Do not run a rebuild simply to launch the Streamlit interface.

## 8. Run Tests

From the repository root:

```powershell
python -m pytest -q
```

A test result applies only to the tests that were discovered and executed. It is not a substitute for a full application and database audit.

## 9. Common Issues

### Python executable not found

Check the environment:

```powershell
Test-Path .\.venv\Scripts\python.exe
python --version
```

If necessary, recreate the environment and install dependencies.

### Streamlit command not found

Use the interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m streamlit run phase25_preview/preview_entry.py --server.port 8504
```

### Port 8504 is already in use

Stop the previous Streamlit process or select another available port.

### Database not found

Check that the required local SQLite database exists under `phase25_preview/data/`.

A clean Git clone does not contain private database files.

### SSI authentication fails

Verify:

- API key and secret.
- SSI service access.
- Base URL.
- Network connectivity.
- Current SSI API documentation and permissions.

Do not print credentials in terminal logs or commit them to source control.

## 10. Safe Maintenance

Before changing scripts or database structures:

1. Check the current Git status.
2. Preserve the last known working commit.
3. Back up the SQLite database.
4. Change one component at a time.
5. Run syntax and relevant functional tests.
6. Review generated audit reports.
7. Commit only intended source and documentation files.

## 11. Security Checklist

Never commit:

- `.env`
- API keys or secrets.
- Personal access tokens.
- Private SQLite databases.
- Large database backups.
- Personal account information.

Use `.env.example` only for placeholder configuration names.
