import json
import subprocess
from pathlib import Path
from datetime import datetime
import os
import sys

# Configuración
SECURITY_FIXES = Path("security-fixes.txt")
PACKAGE_JSON = Path("package.json")

def apply_fix(package, new_version, package_json_path):
    # Leer package.json
    with open(package_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    # Revisar si está en dependencies o devDependencies
    modified = False
    for dep_type in ["dependencies", "devDependencies"]:
        if dep_type in data and package in data[dep_type]:
            data[dep_type][package] = f"^{new_version}"
            modified = True
    
    if modified:
        with open(package_json_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        print(f"✔ Actualizado {package} a {new_version}")
    else:
        print(f"⚠ {package} no encontrado en package.json")

def main():
    if not SECURITY_FIXES.exists():
        raise FileNotFoundError(f"No se encontró {SECURITY_FIXES}")
    
    # Crear nueva rama con timestamp
    branch_name = f"smolagent-updates-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    subprocess.run(["git", "checkout", "-b", branch_name], check=True)
    
    # Leer fixes y aplicarlos
    with open(SECURITY_FIXES, "r", encoding="utf-8") as f:
        for line in f:
            if "," not in line:
                continue
            old, new = line.strip().split(",")
            package_old, _ = old.split("==")
            package_new, new_version = new.split("==")
            apply_fix(package_new, new_version, PACKAGE_JSON)

    # Ejecutar npm install y audit fix para transitivas
    subprocess.run(["npm", "install"], cwd=BASE_DIR, check=True)
    subprocess.run(["npm", "audit", "fix"], cwd=BASE_DIR, check=True)
  
    # Commit y push
    subprocess.run(["git", "add", PACKAGE_JSON], check=True)
  
    result = subprocess.run(["git", "diff", "--cached", "--quiet"])
    if result.returncode == 1:
      # Hay cambios, hacemos commit
      subprocess.run(["git", "commit", "-m", "Smolagent: actualizar dependencias según security-fixes.txt"], check=True)
      subprocess.run(["git", "push", "-u", "origin", branch_name], check=True)
      print(f"✔ Cambios aplicados en rama {branch_name}")
    else:
      print("⚠ No hay cambios para commitear")

if __name__ == "__main__":
    main()
