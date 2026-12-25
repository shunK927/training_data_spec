import json
import re

from config import generate_response
from prompts.specification import build_specification_prompt


REQUIRED_SECTIONS = [
    "overview",
    "data_structure",
    "classification",
    "annotation",
    "data_collection",
    "quality",
    "dataset_composition",
    "workflow",
    "unresolved_items",
]

SECTION_ARRAYS = {
    "overview": ["requirements"],
    "data_structure": ["requirements"],
    "classification": ["requirements", "categories", "exception_handling"],
    "annotation": ["requirements", "procedure", "disagreement_handling"],
    "data_collection": [
        "requirements",
        "collection_methods",
        "acquisition_conditions",
        "diversity_requirements",
    ],
    "quality": [
        "requirements",
        "inspection_methods",
        "exclusion_criteria",
        "duplicate_handling",
        "missing_data_handling",
    ],
    "dataset_composition": [
        "requirements",
        "quantity",
        "class_distribution",
        "split",
        "leakage_prevention",
    ],
}


def parse_json_response(response_text):
    """LLM の 出力 から JSON を解析する."""

    text = response_text.strip()

    # 念のためMarkdownコードブロックを除去
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)

    return json.loads(text)


def validate_result(result):
    """Method A の JSON 構造と参照関係を確認する."""

    errors = []

    if result.get("method") != "A":
        errors.append("method が A ではありません.")

    if "method_version" in result:
        errors.append("method_version は使用しないでください.")

    intermediate = result.get("intermediate_data", {})

    for key in ["questions", "metrics", "taxonomy"]:
        if intermediate.get(key) != []:
            errors.append(
                f"intermediate_data.{key}は空配列である必要があります."
            )

    document = result.get("specification_document")

    if not isinstance(document, dict):
        return ["specification_document が存在しないか, 形式が不正です."]

    for section in REQUIRED_SECTIONS:
        if section not in document:
            errors.append(f"セクションが不足しています: {section}")

    # 各セクションの配列を確認
    for section, array_names in SECTION_ARRAYS.items():
        section_data = document.get(section, {})

        if not isinstance(section_data, dict):
            errors.append(f"{section}の形式が不正です.")
            continue

        for array_name in array_names:
            if not isinstance(section_data.get(array_name), list):
                errors.append(
                    f"{section}.{array_name}が配列ではありません."
                )

    # 仕様項目IDの収集
    specification_ids = set()

    def collect_specification_items(obj):
        if isinstance(obj, dict):
            if "id" in obj and "requirement" in obj:
                specification_id = obj["id"]

                if specification_id in specification_ids:
                    errors.append(
                        f"仕様項目 ID が重複しています: {specification_id}"
                    )

                specification_ids.add(specification_id)

            for value in obj.values():
                collect_specification_items(value)

        elif isinstance(obj, list):
            for item in obj:
                collect_specification_items(item)

    collect_specification_items(document)

    # 未確定事項の参照確認
    unresolved_items = document.get("unresolved_items", [])

    if isinstance(unresolved_items, list):
        unresolved_ids = set()

        for item in unresolved_items:
            if not isinstance(item, dict):
                errors.append("unresolved_itemsに不正な要素があります.")
                continue

            unresolved_id = item.get("id")

            if unresolved_id in unresolved_ids:
                errors.append(
                    f"未確定事項 ID が重複しています: {unresolved_id}"
                )

            unresolved_ids.add(unresolved_id)

            specification_id = item.get("specification_id")

            if specification_id not in specification_ids:
                errors.append(
                    f"未確定事項の参照先が存在しません: {specification_id}"
                )

    return errors


def run(goal):
    print("\n[Method A] LLM による直接的な仕様導出")
    print("学習データ仕様を生成しています...")

    prompt = build_specification_prompt(goal)

    try:
        response_text = generate_response(prompt)
        result = parse_json_response(response_text)

    except json.JSONDecodeError as e:
        print("JSON の解析に失敗しました.")
        print(e)

        return {
            "method": "A",
            "status": "error",
            "message": "JSON parsing failed",
            "raw_response": response_text,
        }

    except Exception as e:
        print("仕様生成中にエラーが発生しました.")
        print(e)

        return {
            "method": "A",
            "status": "error",
            "message": str(e),
        }

    errors = validate_result(result)

    if errors:
        print("\nJSON の構造に問題があります.")

        for error in errors:
            print("-", error)

        result["generation_status"] = "validation_failed"
        result["validation_errors"] = errors

    else:
        result["generation_status"] = "success"
        print("JSON の構造確認が完了しました.")

    document = result.get("specification_document", {})
    unresolved = document.get("unresolved_items", [])

    print("未確定事項数:", len(unresolved))
    
    def count_items(obj):
        count = 0

        if isinstance(obj, dict):
            if "id" in obj and "requirement" in obj:
                count += 1

            for value in obj.values():
                count += count_items(value)

        elif isinstance(obj, list):
            for item in obj:
                count += count_items(item)

        return count

    print("仕様項目数:", count_items(document))

    return result
