#!/usr/bin/env python3
"""Convert a generated training-data specification JSON into a readable Markdown document.

Usage:
    ./venv/bin/python generate_document.py
    ./venv/bin/python generate_document.py outputs/G001_A_20261224_145204.json
    ./venv/bin/python generate_document.py path/to/input.json -o path/to/output.md
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT_DIR / "outputs"

SECTION_TITLES = {
    "overview": "1. データ概要",
    "data_structure": "2. データ構造",
    "classification": "3. 分類・ラベル定義",
    "annotation": "4. アノテーション",
    "data_collection": "5. データ収集",
    "quality": "6. データ品質",
    "dataset_composition": "7. データセット構成",
    "workflow": "8. データセット構築フロー",
    "unresolved_items": "9. 未解決事項・確認事項",
}

FIELD_TITLES = {
    "summary": "概要",
    "requirements": "仕様項目",
    "classification_type": "分類方式",
    "categories": "分類カテゴリ",
    "exception_handling": "例外への対応",
    "procedure": "手順",
    "disagreement_handling": "不一致への対応",
    "collection_methods": "収集・生成方法",
    "acquisition_conditions": "取得条件",
    "diversity_requirements": "多様性に関する要件",
    "inspection_methods": "検査方法",
    "exclusion_criteria": "除外基準",
    "duplicate_handling": "重複データの扱い",
    "missing_data_handling": "欠損データの扱い",
    "quantity": "必要データ量",
    "class_distribution": "クラス分布",
    "split": "データ分割",
    "leakage_prevention": "データリークの防止",
    "steps": "工程",
    "label": "ラベル",
    "definition": "定義",
    "decision_criteria": "判定基準",
    "examples": "具体例",
    "exclusions": "対象外・除外例",
    "status": "確定状況",
    "id": "ID",
    "name": "項目名",
    "requirement": "要求事項",
    "value": "設定値・内容",
    "unit": "単位",
    "constraints": "制約・留意事項",
    "decision_method": "決定方法",
    "reason": "必要な理由",
    "related_specification_ids": "関連する仕様項目",
    "step_id": "工程ID",
    "description": "説明",
    "inputs": "入力",
    "outputs": "出力",
    "conditions": "実施条件",
    "specification_id": "関連する仕様項目 ID",
    "missing_information": "不足している情報",
    "why_needed": "確認が必要な理由",
    "confirmation_question": "確認する質問",
    "priority": "優先度",
}

STATUS_LABELS = {
    "confirmed": "確定",
    "conditionally_confirmed": "条件付きで確定",
    "needs_confirmation": "要確認",
    "not_applicable": "該当なし",
    "draft": "草案",
    "success": "成功",
    "high": "高",
    "medium": "中",
    "low": "低",
}


def display_value(value: Any) -> str:
    """Render a JSON value as readable Markdown without inventing information."""
    if value is None:
        return "未設定"
    if isinstance(value, bool):
        return "はい" if value else "いいえ"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, str):
        return STATUS_LABELS.get(value, value)
    if isinstance(value, list):
        if not value:
            return "なし"
        return "\n".join(f"- {display_value(item)}" for item in value)
    if isinstance(value, dict):
        if not value:
            return "なし"
        lines = []
        for key, nested_value in value.items():
            title = FIELD_TITLES.get(key, key)
            rendered = display_value(nested_value)
            if "\n" in rendered:
                lines.append(f"- **{title}**:\n{indent(rendered, 2)}")
            else:
                lines.append(f"- **{title}**：{rendered}")
        return "\n".join(lines)
    return str(value)


def indent(text: str, spaces: int = 2) -> str:
    prefix = " " * spaces
    return "\n".join(prefix + line if line else line for line in text.splitlines())


def field_line(key: str, value: Any) -> str:
    title = FIELD_TITLES.get(key, key)
    rendered = display_value(value)
    if "\n" in rendered:
        return f"**{title}**\n\n{rendered}"
    return f"**{title}**：{rendered}"


def render_specification_item(item: dict[str, Any]) -> str:
    """Render one standard specification item, retaining all of its fields."""
    item_id = item.get("id", "ID なし")
    name = item.get("name", "名称未設定")
    status = STATUS_LABELS.get(item.get("status"), item.get("status", "未設定"))

    lines = [f"### {item_id}：{name}", f"> 状態：{status}", ""]

    preferred_order = [
        "requirement",
        "value",
        "unit",
        "constraints",
        "decision_criteria",
        "decision_method",
        "reason",
        "related_specification_ids",
    ]
    rendered_keys = set()
    for key in preferred_order:
        if key in item:
            lines.append(field_line(key, item[key]))
            lines.append("")
            rendered_keys.add(key)

    # Keep any additional fields too; the converter must not silently discard JSON data.
    for key, value in item.items():
        if key in rendered_keys or key in {"id", "name", "status"}:
            continue
        lines.append(field_line(key, value))
        lines.append("")

    return "\n".join(lines).rstrip()


def render_record(record: Any, heading_level: int = 3) -> str:
    """Render non-standard objects, workflow steps, and category records."""
    if isinstance(record, str):
        return f"- {record}"
    if not isinstance(record, dict):
        return f"- {display_value(record)}"

    heading = "#" * heading_level
    title_parts = []
    for key in ("step_id", "id", "label", "name"):
        if record.get(key) is not None:
            title_parts.append(str(record[key]))
    title = "：".join(title_parts) if title_parts else "項目"
    lines = [f"{heading} {title}", ""]

    hidden = {"step_id", "id", "label", "name"}
    for key, value in record.items():
        if key in hidden:
            continue
        lines.append(field_line(key, value))
        lines.append("")
    return "\n".join(lines).rstrip()


def render_section(section_key: str, section_data: Any) -> str:
    title = SECTION_TITLES.get(section_key, section_key)
    lines = [f"## {title}", ""]

    if section_key == "unresolved_items":
        if not section_data:
            return "\n".join(lines + ["確認事項はありません."])
        for item in section_data:
            lines.append(render_record(item, 3))
            lines.append("")
        return "\n".join(lines).rstrip()

    if not isinstance(section_data, dict):
        lines.append(display_value(section_data))
        return "\n".join(lines)

    # Show the section's summary/type before its detailed lists.
    for key in ("summary", "classification_type"):
        if key in section_data:
            lines.append(field_line(key, section_data[key]))
            lines.append("")

    # Standard specification items are rendered as detailed entries.
    if "requirements" in section_data:
        lines.append("### 仕様項目")
        lines.append("")
        requirements = section_data.get("requirements") or []
        if requirements:
            for item in requirements:
                lines.append(render_specification_item(item) if isinstance(item, dict)
                             else render_record(item, 4))
                lines.append("")
        else:
            lines.append("仕様項目はありません.")
            lines.append("")

    # Render remaining fields in their original JSON order.
    already_rendered = {"summary", "classification_type", "requirements"}
    for key, value in section_data.items():
        if key in already_rendered:
            continue

        subsection_title = FIELD_TITLES.get(key, key)
        lines.append(f"### {subsection_title}")
        lines.append("")

        if isinstance(value, list):
            if not value:
                lines.append("なし")
            else:
                for entry in value:
                    if isinstance(entry, dict):
                        lines.append(render_record(entry, 4))
                    else:
                        lines.append(f"- {display_value(entry)}")
                    lines.append("")
        elif isinstance(value, dict):
            for nested_key, nested_value in value.items():
                lines.append(field_line(nested_key, nested_value))
                lines.append("")
        else:
            lines.append(display_value(value))
            lines.append("")

    return "\n".join(lines).rstrip()


def unwrap_payload(data: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    """Support both the application's wrapped output and a bare result object."""
    if "result" in data and isinstance(data["result"], dict):
        return data.get("goal", {}), data["result"]
    return data.get("goal", {}), data


def build_markdown(data: dict[str, Any]) -> str:
    goal, result = unwrap_payload(data)
    document = result.get("specification_document", {})

    lines = [
        "# 学習データ仕様書",
        "",
        f"> 生成方法：{result.get('method_name', result.get('method', '未設定'))}",
        f"> 文書状態：{STATUS_LABELS.get(document.get('document_status'), document.get('document_status', '未設定'))}",
        "",
        "## 基本情報",
        "",
    ]

    if goal:
        goal_fields = [
            ("goal_id", "Goal ID"),
            ("description", "研究・開発目的"),
            ("target", "対象"),
            ("input_data", "入力データ"),
            ("task_type", "機械学習タスク"),
            ("objective", "分類・予測の目的"),
            ("data_status", "データの保有状況"),
        ]
        for key, title in goal_fields:
            if key in goal:
                lines.append(f"**{title}**：{display_value(goal[key])}")
                lines.append("")

    for section_key in SECTION_TITLES:
        if section_key not in document:
            lines.extend([f"## {SECTION_TITLES[section_key]}", "", "この章のデータは JSON にありません。", ""])
            continue
        lines.append(render_section(section_key, document[section_key]))
        lines.append("")

    # Include any additional document fields not covered by the expected chapters.
    known = set(SECTION_TITLES) | {"document_status"}
    extra_fields = [key for key in document if key not in known]
    if extra_fields:
        lines.extend(["## その他の情報", ""])
        for key in extra_fields:
            lines.append(field_line(key, document[key]))
            lines.append("")

    # Record generation metadata, if available.
    experiment = data.get("experiment", {})
    if experiment:
        lines.extend(["---", "", "## 生成情報", ""])
        for key, value in experiment.items():
            lines.append(f"**{FIELD_TITLES.get(key, key)}**：{display_value(value)}")
            lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def find_latest_json() -> Path:
    candidates = [
        path for path in OUTPUT_DIR.glob("*.json")
        if path.is_file()
    ]
    if not candidates:
        raise FileNotFoundError(
            f"{OUTPUT_DIR} に JSON ファイルがありません. 先に main.py で仕様を生成してください."
        )
    return max(candidates, key=lambda path: path.stat().st_mtime)


def default_output_path(input_path: Path, goal: dict[str, Any]) -> Path:
    goal_id = goal.get("goal_id", input_path.stem)
    return input_path.with_name(f"{goal_id}_specification.md")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="学習データ仕様 JSON を人間向け Markdown 文書に変換します."
    )
    parser.add_argument(
        "input",
        nargs="?",
        help="入力 JSON. 省略時は outputs 内で最も新しい JSON を使用します.",
    )
    parser.add_argument(
        "-o", "--output",
        help="出力 Markdown ファイルのパス.",
    )
    args = parser.parse_args()

    input_path = Path(args.input).expanduser() if args.input else find_latest_json()
    if not input_path.is_absolute():
        input_path = (Path.cwd() / input_path).resolve()

    if not input_path.exists():
        raise FileNotFoundError(f"入力 JSON が見つかりません: {input_path}")

    with input_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("入力 JSON の最上位はオブジェクトである必要があります.")

    goal, _ = unwrap_payload(data)
    output_path = (
        Path(args.output).expanduser()
        if args.output
        else default_output_path(input_path, goal)
    )
    if not output_path.is_absolute():
        output_path = (Path.cwd() / output_path).resolve()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    markdown = build_markdown(data)
    output_path.write_text(markdown, encoding="utf-8")

    print("Markdown 仕様書を生成しました.")
    print(f"入力 : {input_path}")
    print(f"出力 : {output_path}")
    print(f"文字数: {len(markdown):,}")


if __name__ == "__main__":
    main()
