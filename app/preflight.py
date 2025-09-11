import os, shutil, subprocess, json

CHECK_BINARIES = ["python3", "ansible", "ansible-playbook", "nmap", "git"]
REQUIRED_DIRS = ["data", "logs", "content/ansible-lockdown"]

def which(cmd):
    p = shutil.which(cmd)
    return p or ""

def run(cmd):
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True, shell=True, timeout=10)
        return 0, out.strip()
    except subprocess.CalledProcessError as e:
        return e.returncode, e.output.strip()
    except Exception as e:
        return 1, str(e)

def check_binaries():
    res = []
    for b in CHECK_BINARIES:
        p = which(b)
        ok = bool(p)
        detail = p or "not found"
        res.append({"category":"binaries","name":b,"ok":ok,"detail":detail})
    return res

def check_capabilities():
    # Rough check for nmap capabilities (Linux only)
    rc, out = run("getcap $(which nmap) 2>/dev/null || true")
    ok = "cap_net_raw" in out and "cap_net_admin" in out
    return [{"category":"capabilities","name":"nmap capabilities (raw, admin, bind_service)","ok":ok,"detail":out or "none"}]

def check_python_modules():
    mods = ["flask_sqlalchemy","flask_wtf","apscheduler"]
    res = []
    for m in mods:
        try:
            __import__(m)
            res.append({"category":"python","name":f"python:{m}","ok":True,"detail":"import ok"})
        except Exception as e:
            res.append({"category":"python","name":f"python:{m}","ok":False,"detail":str(e)})
    return res

def check_dirs():
    res = []
    for d in REQUIRED_DIRS:
        ok = os.path.isdir(d) and os.access(d, os.W_OK)
        res.append({"category":"filesystem","name":d,"ok":ok,"detail":"writable" if ok else "missing or not writable"})
    return res

def check_roles():
    path = "content/ansible-lockdown"
    ok = os.path.isdir(path) and any(os.scandir(path))
    return [{"category":"roles","name":path,"ok":ok,"detail":"roles present" if ok else "no roles"}]

def build_suggestion(check):
    name = check.get("name","")
    cat = check.get("category","")
    cmds = []; tip = ""
    if cat == "binaries":
        if name in ("ansible","ansible-playbook"):
            tip = "Install Ansible via APT or inside the project venv."
            cmds = [
                "sudo apt update && sudo apt install -y ansible",
                "python3 -m venv .venv && . .venv/bin/activate && pip install --upgrade pip && pip install 'ansible-core>=2.16,<2.18' 'ansible>=9,<10'"
            ]
        elif name == "nmap":
            tip = "Install Nmap and grant capabilities for -O/-sS without sudo."
            cmds = ["sudo apt update && sudo apt install -y nmap",
                    "sudo setcap cap_net_raw,cap_net_admin,cap_net_bind_service+eip $(which nmap)"]
        elif name == "git":
            tip = "Install Git to fetch ansible-lockdown roles."
            cmds = ["sudo apt update && sudo apt install -y git"]
        elif name == "python3":
            tip = "Install system Python 3 if missing."
            cmds = ["sudo apt update && sudo apt install -y python3 python3-venv python3-dev build-essential"]
    elif cat == "capabilities":
        tip = "Grant Nmap capabilities or run with sudo."
        cmds = ["sudo setcap cap_net_raw,cap_net_admin,cap_net_bind_service+eip $(which nmap)"]
    elif cat == "python":
        mod = name.split("python:",1)[-1]
        tip = f"Install Python module '{mod}' (prefer inside project venv)."
        cmds = [f". .venv/bin/activate && pip install {mod}"]
    elif cat == "filesystem":
        tip = "Create/grant write access to required directories."
        cmds = [f"sudo mkdir -p {name} && sudo chown $USER:$USER {name}"]
    elif cat == "roles":
        tip = "Use Content → Lockdown Roles to fetch roles (e.g., UBUNTU22-CIS)."
    return {"tip": tip, "cmds": cmds}

def run_preflight():
    checks = []
    checks += check_binaries()
    checks += check_capabilities()
    checks += check_python_modules()
    checks += check_dirs()
    checks += check_roles()
    overall_ok = all(c["ok"] for c in checks)
    return {"overall_ok": overall_ok, "checks": checks}

def decorate_with_fixes(result):
    for c in result.get("checks", []):
        if not c.get("ok"):
            c["fix"] = build_suggestion(c)
        else:
            c["fix"] = {"tip":"", "cmds":[]}
    return result
