#!/usr/bin/env python3
"""Validate plugin folders and build the machine-readable registry.json."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.catalog import validate_catalog  # noqa: E402

PLUGINS_DIR = REPO_ROOT / "plugins"
REGISTRY_PATH = REPO_ROOT / "registry.json"
SEMVER = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")
PLUGIN_ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")
SUPPORTED_TYPES = {"source.catalog.rss"}
RISK_FIELDS = {"summary", "terms", "credentials", "scope"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_relative(base: Path, value: str) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("路径不能为空")
    candidate = Path(value)
    if candidate.is_absolute() or ".." in candidate.parts:
        raise ValueError(f"不允许的路径：{value}")
    resolved = (base / candidate).resolve()
    base_resolved = base.resolve()
    if resolved != base_resolved and base_resolved not in resolved.parents:
        raise ValueError(f"路径越出插件目录：{value}")
    return resolved


def validate_risk_notice(manifest: dict) -> None:
    notice = manifest.get("risk_notice")
    if notice is None:
        return
    if not isinstance(notice, dict) or set(notice) != RISK_FIELDS:
        raise ValueError("risk_notice 必须是 null 或包含 summary/terms/credentials/scope 的对象")
    for key in ("summary", "terms", "scope"):
        if not isinstance(notice[key], str) or not notice[key].strip():
            raise ValueError(f"risk_notice.{key} 不能为空")
    credentials = notice["credentials"]
    if not isinstance(credentials, list) or not credentials or not all(
        isinstance(item, str) and item.strip() for item in credentials
    ):
        raise ValueError("risk_notice.credentials 必须是非空字符串数组")


def load_plugin(plugin_dir: Path) -> tuple[dict, list[str]]:
    manifest_path = plugin_dir / "plugin.json"
    if not manifest_path.is_file():
        raise ValueError(f"缺少清单：{manifest_path.relative_to(REPO_ROOT)}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    required = {
        "schema_version",
        "id",
        "name",
        "type",
        "version",
        "description",
        "min_app_version",
        "license",
        "auth",
        "risk_notice",
        "entry",
    }
    missing = required - set(manifest)
    if missing:
        raise ValueError(f"{manifest_path.name}: 缺少字段 {sorted(missing)}")
    extra = set(manifest) - required
    if extra:
        raise ValueError(f"{manifest_path.name}: 未声明字段 {sorted(extra)}")
    if manifest["schema_version"] != 1:
        raise ValueError("schema_version 必须为 1")
    if not isinstance(manifest["id"], str) or not PLUGIN_ID.match(manifest["id"]):
        raise ValueError("id 只能包含小写字母、数字和连字符")
    if manifest["id"] != plugin_dir.name:
        raise ValueError(f"插件 id ({manifest['id']}) 必须与目录名 ({plugin_dir.name}) 一致")
    if not isinstance(manifest["name"], str) or not manifest["name"].strip():
        raise ValueError("name 不能为空")
    if manifest["type"] not in SUPPORTED_TYPES:
        raise ValueError(f"不支持的插件类型：{manifest['type']}")
    for key in ("version", "min_app_version"):
        if not isinstance(manifest[key], str) or not SEMVER.match(manifest[key]):
            raise ValueError(f"{key} 必须为 x.y.z")
    if not isinstance(manifest["description"], str) or not manifest["description"].strip():
        raise ValueError("description 不能为空")
    if not isinstance(manifest["license"], str) or not manifest["license"].strip():
        raise ValueError("license 不能为空")
    if not isinstance(manifest["auth"], str) or not manifest["auth"].strip():
        raise ValueError("auth 不能为空")
    validate_risk_notice(manifest)

    entry = manifest["entry"]
    if not isinstance(entry, dict) or set(entry) != {"catalog", "opml_dir", "checksums", "packs"}:
        raise ValueError("entry 必须包含 catalog/opml_dir/checksums/packs")
    catalog_path = safe_relative(plugin_dir, entry["catalog"])
    opml_dir = safe_relative(plugin_dir, entry["opml_dir"])
    checksums_path = safe_relative(plugin_dir, entry["checksums"])
    if not catalog_path.is_file():
        raise ValueError(f"清单指向的 catalog 不存在：{entry['catalog']}")
    if not opml_dir.is_dir():
        raise ValueError(f"清单指向的 opml_dir 不存在：{entry['opml_dir']}")
    if not checksums_path.is_file():
        raise ValueError(f"清单指向的 checksums 不存在：{entry['checksums']}")

    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    errors = validate_catalog(catalog)
    if errors:
        raise ValueError("RSS catalog 校验失败：" + "；".join(errors))

    packs = entry["packs"]
    if not isinstance(packs, dict) or not packs:
        raise ValueError("entry.packs 不能为空")
    listed_files = set()
    for pack_id, pack in packs.items():
        if not isinstance(pack, dict) or set(pack) != {"label", "file"}:
            raise ValueError(f"pack {pack_id} 必须包含 label 与 file")
        if not isinstance(pack["label"], str) or not pack["label"].strip():
            raise ValueError(f"pack {pack_id} label 不能为空")
        file_name = pack["file"]
        if not isinstance(file_name, str) or Path(file_name).name != file_name or not file_name.endswith(".opml"):
            raise ValueError(f"pack {pack_id} 文件名不合法")
        if not (opml_dir / file_name).is_file():
            raise ValueError(f"pack {pack_id} 文件不存在：{file_name}")
        listed_files.add(file_name)
    opml_files = {path.name for path in opml_dir.glob("*.opml")}
    unlisted = sorted(opml_files - listed_files)
    if unlisted:
        raise ValueError(f"opml 目录存在未登记文件：{unlisted}")

    files = [manifest_path, catalog_path, checksums_path]
    files.extend(sorted(opml_dir.glob("*.opml"), key=lambda item: item.name))
    return manifest, [str(path.relative_to(REPO_ROOT)) for path in files]


def build_registry() -> dict:
    plugins = []
    if not PLUGINS_DIR.is_dir():
        raise ValueError("缺少 plugins 目录")
    plugin_dirs = sorted(path for path in PLUGINS_DIR.iterdir() if path.is_dir())
    if not plugin_dirs:
        raise ValueError("plugins 目录为空")
    for plugin_dir in plugin_dirs:
        manifest, files = load_plugin(plugin_dir)
        plugins.append(
            {
                "id": manifest["id"],
                "name": manifest["name"],
                "type": manifest["type"],
                "version": manifest["version"],
                "min_app_version": manifest["min_app_version"],
                "manifest": f"plugins/{manifest['id']}/plugin.json",
                "path": f"plugins/{manifest['id']}",
                "risk_notice": manifest["risk_notice"],
                "files": {path: sha256_file(REPO_ROOT / path) for path in files},
            }
        )
    return {"schema_version": 1, "repository": "liushu-plugin", "plugins": plugins}


def render(registry: dict) -> str:
    return json.dumps(registry, ensure_ascii=False, indent=2) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="只校验，不写入 registry.json")
    args = parser.parse_args()
    try:
        registry = build_registry()
    except (ValueError, json.JSONDecodeError) as error:
        raise SystemExit(f"plugin validation failed: {error}")
    output = render(registry)
    if args.check:
        if not REGISTRY_PATH.is_file() or REGISTRY_PATH.read_text(encoding="utf-8") != output:
            raise SystemExit("registry.json 已过期，请运行 python scripts/build_registry.py")
        print(f"registry valid: {len(registry['plugins'])} plugin(s)")
        return
    REGISTRY_PATH.write_text(output, encoding="utf-8")
    print(f"wrote registry.json: {len(registry['plugins'])} plugin(s)")


if __name__ == "__main__":
    main()
