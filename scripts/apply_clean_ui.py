#!/usr/bin/env python3
"""Apply restrained light theme, corners, spacing, dashboard sizing, and update-repo patches to FlClash.

Usage:
    python3 scripts/apply_clean_ui.py --target /path/to/FlClash
    python3 scripts/apply_clean_ui.py --target /path/to/FlClash --repo <username>/<repo>
    python3 scripts/apply_clean_ui.py --target /path/to/FlClash --dry-run
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

DEFAULT_UPDATE_REPO = "concord-net/FlClash"


def replace_exact(
    content: str,
    pattern: str,
    replacement: str,
    label: str,
    *,
    flags: int = 0,
    expected_count: int = 1,
) -> str:
    new_content, count = re.subn(pattern, replacement, content, flags=flags)
    if count != expected_count:
        raise RuntimeError(
            f"[PATCH FAILED] {label}: expected {expected_count} match(es), found {count}."
        )
    return new_content


def patch_file(path: Path, transform, *, dry_run: bool) -> bool:
    if not path.is_file():
        raise FileNotFoundError(f"Expected upstream file not found: {path}")
    original = path.read_text(encoding="utf-8")
    updated = transform(original)
    changed = updated != original
    if changed and not dry_run:
        path.write_text(updated, encoding="utf-8", newline="\n")
    return changed


def patch_theme_provider(text: str) -> str:
    if ".toCleanTheme()" in text:
        return text
    return replace_exact(
        text,
        r"(\.toPureBlack\(pureBlack\))(;)",
        r"\g<1>.toCleanTheme()\g<2>",
        "lib/providers/state/theme.dart -> hook toCleanTheme()",
    )


def patch_state_library(text: str) -> str:
    import_line = "import 'package:fl_clash/common/clean_theme.dart';"
    if import_line in text:
        return text
    return replace_exact(
        text,
        r"(import 'package:fl_clash/common/common\.dart';)",
        rf"\g<1>\n{import_line}",
        "lib/providers/state.dart -> import clean_theme.dart",
    )


def make_patch_constant(update_repo: str):
    def patch_constant(text: str) -> str:
        # Redirect in-app update checks and downloads to the custom release repository.
        text = replace_exact(
            text,
            r"const repository = '[^']+';",
            f"const repository = '{update_repo}';",
            "lib/common/constant.dart -> repository",
        )
        # Change default accent from coral red (0xFFF44847) to restrained slate blue (0xFF2F6FED).
        text = replace_exact(
            text,
            r"const defaultPrimaryColor = 0x[0-9A-Fa-f]{8};",
            "const defaultPrimaryColor = 0xFF2F6FED;",
            "lib/common/constant.dart -> defaultPrimaryColor",
        )
        return text

    return patch_constant


def patch_layout(text: str) -> str:
    return replace_exact(
        text,
        r"(double cardSpacingOf\(BuildContext context, ViewMode viewMode\)\s*=>\s*switch \(viewMode\)\s*\{\s*)"
        r"ViewMode\.mobile\s*=>\s*[0-9.]+,\s*"
        r"ViewMode\.laptop\s*=>\s*[0-9.]+,\s*"
        r"ViewMode\.desktop\s*=>\s*[0-9.]+,",
        r"\g<1>ViewMode.mobile => 6.0,\n      ViewMode.laptop => 9.0,\n      ViewMode.desktop => 10.0,",
        "lib/common/layout.dart -> cardSpacingOf",
    )


def patch_dashboard_layout(text: str) -> str:
    replacements = [
        (
            "DashboardRowHeights.top",
            r"top = \(density\.isCompact \? [0-9.]+ : [0-9.]+\) \* scale,",
            "top = (density.isCompact ? 156 : 176) * scale,",
        ),
        (
            "DashboardRowHeights.control",
            r"control = \(density\.isCompact \? [0-9.]+ : [0-9.]+\) \* scale,",
            "control = (density.isCompact ? 48 : 54) * scale,",
        ),
        (
            "DashboardRowHeights.middle",
            r"middle = \(density\.isCompact \? [0-9.]+ : [0-9.]+\) \* scale,",
            "middle = (density.isCompact ? 134 : 148) * scale,",
        ),
        (
            "DashboardRowHeights.summary",
            r"summary = \(density\.isCompact \? [0-9.]+ : [0-9.]+\) \* scale;",
            "summary = (density.isCompact ? 96 : 100) * scale;",
        ),
    ]
    for label, pattern, repl in replacements:
        text = replace_exact(text, pattern, repl, f"lib/views/dashboard/layout.dart -> {label}")
    return text


def patch_dashboard_style(text: str) -> str:
    replacements = [
        (
            "DashboardCorner.desktopCard",
            r"static const desktopCard = [0-9.]+;",
            "static const desktopCard = 10.0;",
        ),
        (
            "DashboardCorner.mobileCard",
            r"static const mobileCard = [0-9.]+;",
            "static const mobileCard = 12.0;",
        ),
        (
            "DashboardCorner.block",
            r"static const block = [0-9.]+;",
            "static const block = 8.0;",
        ),
        (
            "DashboardCorner.mobileBlock",
            r"static const mobileBlock = [0-9.]+;",
            "static const mobileBlock = 8.0;",
        ),
        (
            "DashboardCorner.tab",
            r"static const tab = [0-9.]+;",
            "static const tab = 8.0;",
        ),
        (
            "DashboardCorner.tableHeader",
            r"static const tableHeader = [0-9.]+;",
            "static const tableHeader = 6.0;",
        ),
        (
            "DashboardCorner.badge",
            r"static const badge = [0-9.]+;",
            "static const badge = 6.0;",
        ),
        (
            "LargeCardInsets.narrow",
            r"static const narrow = EdgeInsets\.symmetric\(horizontal:\s*[0-9.]+,\s*vertical:\s*[0-9.]+\);",
            "static const narrow = EdgeInsets.symmetric(horizontal: 14, vertical: 12);",
        ),
        (
            "LargeCardInsets.wide",
            r"static const wide = EdgeInsets\.symmetric\(horizontal:\s*[0-9.]+,\s*vertical:\s*[0-9.]+\);",
            "static const wide = EdgeInsets.symmetric(horizontal: 16, vertical: 13);",
        ),
    ]
    for label, pattern, repl in replacements:
        text = replace_exact(text, pattern, repl, f"lib/views/dashboard/style.dart -> {label}")
    return text


def patch_dashboard_card(text: str) -> str:
    return replace_exact(
        text,
        r"(DashboardDensity\.compact => const EdgeInsets\.symmetric\(\s*)"
        r"horizontal:\s*[0-9.]+,\s*"
        r"vertical:\s*[0-9.]+,",
        r"\g<1>horizontal: 14,\n    vertical: 11,",
        "lib/views/dashboard/widgets/card.dart -> dashboardCardPadding(compact)",
    )


def patch_dashboard_view(text: str) -> str:
    text = replace_exact(
        text,
        r"const _maxColumnWidth = [0-9.]+;",
        "const _maxColumnWidth = 360.0;",
        "lib/views/dashboard/dashboard.dart -> _maxColumnWidth",
    )
    text = replace_exact(
        text,
        r"(EdgeInsetsDirectional _desktopPaddingOf\(BuildContext context\) =>\s*"
        r"EdgeInsetsDirectional\.fromSTEB\(\s*)"
        r"[0-9.]+,\s*"
        r"(context\.contentTopPadding,\s*)"
        r"[0-9.]+,\s*"
        r"[0-9.]+(\s*\+\s*MediaQuery\.paddingOf\(context\)\.bottom,)",
        r"\g<1>14,\n      \g<2>18,\n      18\g<3>",
        "lib/views/dashboard/dashboard.dart -> _desktopPaddingOf",
    )
    return text


def patch_prism_shape(text: str) -> str:
    replacements = [
        ("AppCorner.sm", r"static const double sm = [0-9.]+;", "static const double sm = 6;"),
        ("AppCorner.md", r"static const double md = [0-9.]+;", "static const double md = 10;"),
        ("AppCorner.lg", r"static const double lg = [0-9.]+;", "static const double lg = 12;"),
        ("AppCorner.xl", r"static const double xl = [0-9.]+;", "static const double xl = 14;"),
        ("AppCorner.xxl", r"static const double xxl = [0-9.]+;", "static const double xxl = 16;"),
        (
            "AppCorner.listGroup",
            r"static const double listGroup = [0-9.]+;",
            "static const double listGroup = 12;",
        ),
        (
            "AppCorner.alert",
            r"static const double alert = [0-9.]+;",
            "static const double alert = 14;",
        ),
    ]
    for label, pattern, repl in replacements:
        text = replace_exact(text, pattern, repl, f"prism_ui/lib/shape.dart -> {label}")
    return text


def patch_prism_metrics(text: str) -> str:
    replacements = [
        (
            "baseInfoEdgeInsetsOf",
            r"EdgeInsets\.all\([0-9.]+\.mAp\(context\)\);",
            "EdgeInsets.all(12.mAp(context));",
        ),
        (
            "infoSectionSpacing",
            r"const infoSectionSpacing = [0-9.]+;",
            "const infoSectionSpacing = 12.0;",
        ),
        (
            "infoSectionContentGap",
            r"const infoSectionContentGap = [0-9.]+;",
            "const infoSectionContentGap = 6.0;",
        ),
        (
            "figureCardPadding",
            r"const figureCardPadding = EdgeInsets\.symmetric\(horizontal:\s*[0-9.]+,\s*vertical:\s*[0-9.]+\);",
            "const figureCardPadding = EdgeInsets.symmetric(horizontal: 12, vertical: 9);",
        ),
        (
            "listHeaderGap",
            r"const listHeaderGap = [0-9.]+;",
            "const listHeaderGap = 5.0;",
        ),
        (
            "viewSwitcherHeight",
            r"const viewSwitcherHeight = [0-9.]+;",
            "const viewSwitcherHeight = 38.0;",
        ),
        (
            "ListInsets.compact",
            r"static const compact = ListInsets\._\(margin:\s*[0-9.]+,\s*leading:\s*[0-9.]+\);",
            "static const compact = ListInsets._(margin: 12, leading: 12);",
        ),
        (
            "ListInsets.regular",
            r"static const regular = ListInsets\._\(margin:\s*[0-9.]+,\s*leading:\s*[0-9.]+\);",
            "static const regular = ListInsets._(margin: 14, leading: 14);",
        ),
        (
            "ListInsets.wide",
            r"static const wide = ListInsets\._\(margin:\s*[0-9.]+,\s*leading:\s*[0-9.]+\);",
            "static const wide = ListInsets._(margin: 16, leading: 14);",
        ),
        (
            "listSectionGap",
            r"const listSectionGap = [0-9.]+;",
            "const listSectionGap = 20.0;",
        ),
        (
            "listRowMinHeight",
            r"const listRowMinHeight = [0-9.]+;",
            "const listRowMinHeight = 40.0;",
        ),
        (
            "listRowVerticalPadding",
            r"const listRowVerticalPadding = [0-9.]+;",
            "const listRowVerticalPadding = 11.0;",
        ),
        (
            "listTwoLineRowVerticalPadding",
            r"const listTwoLineRowVerticalPadding = [0-9.]+;",
            "const listTwoLineRowVerticalPadding = 8.0;",
        ),
        (
            "pageToolbarHeight",
            r"const pageToolbarHeight = [0-9.]+;",
            "const pageToolbarHeight = 58.0;",
        ),
        (
            "sheetToolbarHeight",
            r"const sheetToolbarHeight = [0-9.]+;",
            "const sheetToolbarHeight = 44.0;",
        ),
        (
            "sheetAppBarHeight",
            r"const sheetAppBarHeight = [0-9.]+;",
            "const sheetAppBarHeight = 56.0;",
        ),
        (
            "appBarContentGap",
            r"const appBarContentGap = [0-9.]+;",
            "const appBarContentGap = 8.0;",
        ),
        (
            "listBadgeSize",
            r"const listBadgeSize = [0-9.]+;",
            "const listBadgeSize = 26.0;",
        ),
        (
            "listBadgeGlyphSize",
            r"const listBadgeGlyphSize = [0-9.]+;",
            "const listBadgeGlyphSize = 17.0;",
        ),
        (
            "listBadgeTitleGap",
            r"const listBadgeTitleGap = [0-9.]+;",
            "const listBadgeTitleGap = 10.0;",
        ),
        (
            "listLeadingTitleGap",
            r"const listLeadingTitleGap = [0-9.]+;",
            "const listLeadingTitleGap = 12.0;",
        ),
    ]
    for label, pattern, repl in replacements:
        text = replace_exact(text, pattern, repl, f"prism_ui/lib/metrics.dart -> {label}")
    return text


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Apply clean light theme, restrained corners, spacing, dashboard sizing, and update repo to FlClash."
    )
    parser.add_argument(
        "--target",
        required=True,
        type=Path,
        help="Path to the checked-out concord-net/FlClash repository root.",
    )
    parser.add_argument(
        "--repo",
        default=DEFAULT_UPDATE_REPO,
        help=f"GitHub owner/repo for in-app auto-updates (default: {DEFAULT_UPDATE_REPO}).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate all patch targets without writing changes.",
    )
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    clean_theme_src = repo_root / "patches" / "clean_theme.dart"
    if not clean_theme_src.is_file():
        raise FileNotFoundError(f"Missing patch file: {clean_theme_src}")

    target = args.target.resolve()
    clean_theme_dst = target / "lib" / "common" / "clean_theme.dart"

    if not args.dry_run:
        clean_theme_dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(clean_theme_src, clean_theme_dst)
    print(f"[OK] copy -> {clean_theme_dst.relative_to(target)}")

    tasks = [
        (target / "lib" / "providers" / "state.dart", patch_state_library),
        (target / "lib" / "providers" / "state" / "theme.dart", patch_theme_provider),
        (target / "lib" / "common" / "constant.dart", make_patch_constant(args.repo)),
        (target / "lib" / "common" / "layout.dart", patch_layout),
        (target / "lib" / "views" / "dashboard" / "layout.dart", patch_dashboard_layout),
        (target / "lib" / "views" / "dashboard" / "style.dart", patch_dashboard_style),
        (target / "lib" / "views" / "dashboard" / "widgets" / "card.dart", patch_dashboard_card),
        (target / "lib" / "views" / "dashboard" / "dashboard.dart", patch_dashboard_view),
        (target / "plugins" / "prism_ui" / "lib" / "shape.dart", patch_prism_shape),
        (target / "plugins" / "prism_ui" / "lib" / "metrics.dart", patch_prism_metrics),
    ]

    for file_path, fn in tasks:
        changed = patch_file(file_path, fn, dry_run=args.dry_run)
        status = "patched" if changed else "unchanged"
        print(f"[OK] {status:9s} -> {file_path.relative_to(target)}")

    mode = "DRY-RUN PASSED" if args.dry_run else "ALL PATCHES APPLIED"
    print(f"\n{mode}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
