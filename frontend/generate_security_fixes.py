import json
from pathlib import Path

# Ruta al reporte de Snyk (ajústala si es necesario)
REPORT_PATH = Path("snyk-report.json")
OUTPUT_PATH = Path("security-fixes.txt")

def main():
    if not REPORT_PATH.exists():
        raise FileNotFoundError(f"No se encuentra {REPORT_PATH}")

    with REPORT_PATH.open("r", encoding="utf-8") as f:
        report = json.load(f)

    vulnerabilities = report.get("vulnerabilities", [])
    lines = []

    for v in vulnerabilities:
        if not v.get("isUpgradable"):
            continue

        upgrade_path = v.get("upgradePath")
        if not upgrade_path:
            continue

        package = v.get("packageName")
        current_version = v.get("version")

        # Última entrada del upgradePath → versión recomendada
        last_upgrade = upgrade_path[-1]  # ej: "express@4.17.3"
        recommended_version = last_upgrade.split("@")[-1]

        line = f"{package}=={current_version}, {package}=={recommended_version}"
        lines.append(line)

    OUTPUT_PATH.write_text("\n".join(lines), encoding="utf-8")

    print(f"✔ Generado {OUTPUT_PATH} con {len(lines)} vulnerabilidades")

if __name__ == "__main__":
    main()
