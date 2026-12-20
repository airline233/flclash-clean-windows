#!/usr/bin/env python3
"""Extract prebuilt Windows Core + Helper artifacts from an official FlClash portable zip
and replace `plugins/setup/hook/build.dart` with a no-op hook so `tool/package.dart`
passes its `pubspec.yaml` guard while skipping Concord/Go/Helper compilation.

Usage:
    python3 scripts/extract_prebuilt_core.py \
        --portable-zip FlClash-0.9.6-windows-amd64-portable.zip \
        --target upstream
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import zipfile
from pathlib import Path

NOOP_HOOK = """import 'package:hooks/hooks.dart';

void main(List<String> args) async {
  await build(args, (input, output) async {
    // Prebuilt Core and Helper were extracted into libclash/ from the official release.
  });
}
"""


def stub_setup_build_hook(hook_path: Path) -> None:
    if not hook_path.is_file():
        raise FileNotFoundError(f"Expected setup build hook not found: {hook_path}")
    original = hook_path.read_text(encoding="utf-8")
    if original == NOOP_HOOK:
        print(f"[OK] setup build hook already stubbed -> {hook_path.name}")
        return
    if "CoreBuilder" not in original:
        raise RuntimeError(
            f"Unexpected content in {hook_path}; expected CoreBuilder invocation."
        )
    hook_path.write_text(NOOP_HOOK, encoding="utf-8", newline="\n")
    print("[OK] stubbed plugins/setup/hook/build.dart to skip core compilation")


def extract_core_set(zip_path: Path, target_root: Path, platform_key: str = "windows-x64") -> None:
    if not zip_path.is_file():
        raise FileNotFoundError(f"Portable zip not found: {zip_path}")

    with zipfile.ZipFile(zip_path, "r") as zf:
        names = zf.namelist()
        manifest_candidates = [
            n for n in names if n == "manifest.json" or n.endswith("/manifest.json")
        ]
        # Prefer the shallowest manifest.json (root of the portable bundle).
        manifest_candidates.sort(key=lambda s: (s.count("/"), len(s)))
        if not manifest_candidates:
            raise RuntimeError(
                f"No manifest.json found inside {zip_path.name}; cannot locate prebuilt core files."
            )

        manifest_entry = manifest_candidates[0]
        prefix = manifest_entry[: -len("manifest.json")]
        manifest_bytes = zf.read(manifest_entry)
        manifest = json.loads(manifest_bytes.decode("utf-8"))
        files = manifest.get("files")
        if not isinstance(files, list) or not files:
            raise RuntimeError(f"Invalid or empty `files` list in {manifest_entry}: {manifest}")

        artifacts_dir = target_root / "libclash" / platform_key
        set_name = "prebuilt"
        set_dir = artifacts_dir / set_name
        if set_dir.exists():
            shutil.rmtree(set_dir)
        set_dir.mkdir(parents=True, exist_ok=True)

        extracted: list[str] = []
        for fname in files:
            member = f"{prefix}{fname}"
            if member not in names:
                raise RuntimeError(
                    f"Manifest lists `{fname}` but `{member}` was not found in {zip_path.name}"
                )
            out_file = set_dir / fname
            out_file.parent.mkdir(parents=True, exist_ok=True)
            out_file.write_bytes(zf.read(member))
            extracted.append(fname)

        if "manifest.json" not in extracted:
            (set_dir / "manifest.json").write_bytes(manifest_bytes)

        (artifacts_dir / "current").write_text(f"{set_name}\n", encoding="utf-8", newline="\n")
        print(
            f"[OK] extracted {len(extracted)} core artifact(s) to "
            f"{set_dir.relative_to(target_root)}: {', '.join(extracted)}"
        )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Reuse official prebuilt FlClash Windows core artifacts and skip core compilation."
    )
    parser.add_argument(
        "--portable-zip",
        required=True,
        type=Path,
        help="Path to the official FlClash-*-windows-amd64-portable.zip archive.",
    )
    parser.add_argument(
        "--target",
        required=True,
        type=Path,
        help="Path to the checked-out concord-net/FlClash repository root.",
    )
    parser.add_argument(
        "--platform-key",
        default="windows-x64",
        help="CMake FLUTTER_TARGET_PLATFORM key under libclash/ (default: windows-x64).",
    )
    args = parser.parse_args()

    target = args.target.resolve()
    extract_core_set(args.portable_zip.resolve(), target, platform_key=args.platform_key)
    stub_setup_build_hook(target / "plugins" / "setup" / "hook" / "build.dart")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
