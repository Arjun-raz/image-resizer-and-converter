# Event-Driven Image Resizer (Serverless Pipeline)

Local-first event-driven image thumbnail pipeline using Python and `Pillow`, with cloud-ready Terraform definitions in `infra/terraform/main.tf`.

## Quick Start (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest -q
```

## Run Watcher

```powershell
python -m src.local_watcher
```

Drop `.jpg`, `.jpeg`, `.png`, or `.webp` files into `data/uploads/` to generate thumbnails in `data/thumbnails/`.
