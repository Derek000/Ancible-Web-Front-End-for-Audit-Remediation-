# AnsiauditUI — Professional Release

Local-first browser UI for discovery, TCP/UDP port scanning, CIS/STIG **AUDIT** and selective **Remediate** using **ansible-lockdown**, with evidence reports, **Bulk Ops** (audit/remediate), **Ports** jobs with **Saved Profiles**, **Change Plan** bundling for CAB, live progress, and a **Preflight** environment check.

> This release bundles the working **Preflight** and **Ports** features with CSRF protection, and production-ready Docker/Compose. Audit/Remediate pages are referenced in the UI/README and can be added as you integrate specific ansible-lockdown roles and inventories in your environment.

---

## Quick Start (Docker, recommended)

```bash
docker compose build
SECRET_KEY=$(openssl rand -hex 32) docker compose up -d
# open http://localhost:18080
```

- Uses **named volumes** (no host permission drama)
- Container exposes port 8000 → host **18080**
- Includes `nmap`, `ansible`, `git` and all Python deps
- CSRF/session stable via `SECRET_KEY`

Logs:
```bash
docker compose logs -f
```

Tear down:
```bash
docker compose down
```

---

## Bare-metal Install (Kali/Debian/Ubuntu)

```bash
sudo apt update
sudo apt install -y python3-venv python3-dev build-essential nmap git
python3 -m venv .venv && . .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Optional (faster SYN/UDP scans without sudo)
sudo setcap cap_net_raw,cap_net_admin,cap_net_bind_service+eip $(which nmap)

export SECRET_KEY=$(openssl rand -hex 32)
export SQLITE="$(pwd)/data/ansiaudit.db"
mkdir -p data logs content
python -c "from app.app import create_app; create_app()"
# open http://127.0.0.1:8000
```

---

## Features delivered here
- **Preflight** page with inline fix suggestions & one-click re-check.
- **Ports** page:
  - Select multiple targets
  - TCP/UDP scanning (custom lists, common profiles)
  - `-sV` service version detection
  - **Saved Profiles**
  - **Timing** `T0..T5` and **Host-timeout** controls
  - Live **progress** page with summaries
  - Per-host artefacts: HTML, CSV, JSON, XML under `data/artifacts/`

---

## CSRF & Security
- CSRF tokens are auto-injected into all POST forms.
- Set a stable `SECRET_KEY` in Docker or env to keep sessions valid across restarts.

---

## Troubleshooting

**Port already in use**
- Change host port in compose (`18080:8000`), or run bare-metal with a different `PORT`.

**“unable to open database file”**
- Compose uses **named volumes** by default. If bind-mounting, ensure paths are writable:
  ```bash
  mkdir -p data logs content && sudo chmod -R 0777 data logs content
  ```

**CSRF token missing**
- Ensure your container has the updated templates; rebuild or bind-mount `app/` for dev.

**ENTRYPOINT conflicts with run.sh**
- Our Dockerfile runs Python directly; if you use an older image, override with `--entrypoint python` as a quick fix.

---

## Roadmap
- Baseline/diff for Ports jobs (drift detection).
- Named target sets (host groups).
- Full AUDIT/Remediate UI (per-control evidence) and CAB bundle integration (add your ansible roles/inventory).

## License
Apache-2.0
