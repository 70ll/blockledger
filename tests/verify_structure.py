"""Dependency-free stage-one repository, asset-boundary, and health-contract check.

Run from any directory: python tests/verify_structure.py
The script inspects source only; it does not start services or change files.
"""

from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
DOCS = (
    "docs/requirements.md",
    "docs/ui-spec.md",
    "docs/animation-spec.md",
    "docs/api-contract.md",
    "docs/test-plan.md",
)
FILES = (
    "AGENTS.md",
    "README.md",
    "frontend/src/components/PixelButton.vue",
    "frontend/src/components/BookLayout.vue",
    "frontend/src/components/Sidebar.vue",
    "frontend/src/components/EmeraldCounter.vue",
    "frontend/src/components/AchievementToast.vue",
    "frontend/src/views/LedgerView.vue",
    "frontend/src/views/BookshelfView.vue",
    "frontend/src/views/SavingsView.vue",
    "frontend/src/views/StatisticsView.vue",
    "frontend/src/views/AchievementsView.vue",
    "frontend/src/views/SettingsView.vue",
    "backend/app/db/session.py",
    "backend/app/api/auth.py",
    "backend/app/api/transactions.py",
    "backend/app/api/savings.py",
    "backend/app/api/statistics.py",
    "backend/app/api/achievements.py",
    "backend/app/api/settings.py",
)
DIRECTORIES = (
    "docs/design-reference",
    "frontend/public",
    "frontend/src/assets/minecraft",
    "frontend/src/assets/minecraft/gui/book",
    "frontend/src/assets/minecraft/gui/buttons",
    "frontend/src/assets/minecraft/gui/advancements",
    "frontend/src/assets/minecraft/blocks/chiseled_bookshelf",
    "frontend/src/assets/minecraft/items",
    "frontend/src/assets/minecraft/savings/glass_jar",
    "frontend/src/assets/minecraft/audio",
    "frontend/src/animations",
    "frontend/src/stores",
    "frontend/src/services",
    "frontend/src/router",
    "backend/app/api",
    "backend/app/models",
    "backend/app/schemas",
    "backend/app/services",
    "backend/app/core",
    "backend/app/db",
    "backend/app/repositories",
    "backend/alembic",
    "backend/tests",
)
ROUTES = (
    "/ledger",
    "/history",
    "/savings",
    "/statistics",
    "/achievements",
    "/settings",
)
REFERENCE_IMAGES = (
    "本月记账.jpg",
    "本月记账添加记录页面.jpg",
    "往期账单.jpg",
    "存钱罐.jpg",
    "统计与图表.jpg",
    "成就.jpg",
    "成就弹出.jpg",
    "设置.jpg",
)


def source_files(directory: Path, suffixes: set[str]) -> list[Path]:
    if not directory.is_dir():
        return []
    excluded = {"node_modules", "dist", "build", ".next", "__pycache__", ".venv"}
    return [
        path for path in directory.rglob("*")
        if path.is_file()
        and path.suffix.lower() in suffixes
        and not any(part in excluded for part in path.relative_to(directory).parts)
    ]


def main() -> int:
    errors: list[str] = []
    for name in DOCS:
        path = ROOT / name
        if not path.is_file() or not path.read_text(encoding="utf-8").strip():
            errors.append(f"missing or empty document: {name}")
    for name in FILES:
        path = ROOT / name
        if not path.is_file() or not path.read_text(encoding="utf-8").strip():
            errors.append(f"missing or empty file: {name}")
    for name in DIRECTORIES:
        if not (ROOT / name).is_dir():
            errors.append(f"missing directory: {name}/")

    for name in REFERENCE_IMAGES:
        if not (ROOT / "docs" / "design-reference" / name).is_file():
            errors.append(f"missing design reference: {name}")
    runtime_images = source_files(ROOT / "frontend" / "src" / "assets" / "minecraft", {".jpg", ".jpeg"})
    for path in runtime_images:
        if path.name in REFERENCE_IMAGES:
            errors.append(f"design reference mixed into runtime assets: {path}")

    frontend = ROOT / "frontend"
    backend = ROOT / "backend"
    if not frontend.is_dir():
        errors.append("missing directory: frontend/")
    if not backend.is_dir():
        errors.append("missing directory: backend/")

    router_sources = source_files(frontend / "src" / "router", {".ts", ".tsx", ".js", ".jsx"})
    router_sources = [path for path in router_sources if ".test." not in path.name and ".spec." not in path.name]
    if frontend.is_dir() and not router_sources:
        errors.append("no frontend router source files found")
    else:
        joined = "\n".join(path.read_text(encoding="utf-8", errors="replace") for path in router_sources)
        for route in ROUTES:
            if route not in joined:
                errors.append(f"route not declared in frontend router source: {route}")

    backend_sources = source_files(backend / "app", {".py"})
    if backend.is_dir() and not backend_sources:
        errors.append("no backend Python source files found")
    else:
        joined = "\n".join(path.read_text(encoding="utf-8", errors="replace") for path in backend_sources)
        if "/api/v1/health" not in joined and not ("/api/v1" in joined and "/health" in joined):
            errors.append("health endpoint path not found in backend source")
        if '"ok"' not in joined and "'ok'" not in joined:
            errors.append("health response status 'ok' not found in backend source")

    if errors:
        for error in errors:
            print(f"FAIL {error}")
        return 1
    print("PASS stage-one documents, asset separation, source directories, routes, and health contract markers")
    return 0


if __name__ == "__main__":
    sys.exit(main())
