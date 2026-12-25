import json
from datetime import datetime
from pathlib import Path
from dataclasses import asdict

from schemas import Goal
from methods import method_a, method_b, method_c


OUTPUT_DIR = Path("outputs")

METHODS = {
    "A": method_a,
    "B": method_b,
    "C": method_c,
}


def input_goal():
    """実験目的に関する情報を入力する"""

    print("\n=== 実験目的の入力 ===")

    goal_id = input("Goal ID（例：G001）: ").strip()
    description = input("研究・開発の目的: ").strip()
    target = input("対象: ").strip()
    input_data = input("入力データ: ").strip()
    task_type = input("機械学習タスク（例：image_classification）: ").strip()
    objective = input("達成したい分類・検出などの目的: ").strip()

    print("\nデータの保有状況")
    print("1: すでに保有している")
    print("2: 一部保有している")
    print("3: まだ収集していない")
    print("4: 未定")

    status_options = {
        "1": "available",
        "2": "partially_available",
        "3": "not_collected",
        "4": "undecided",
    }

    while True:
        status_choice = input("選択（1～4）: ").strip()
        if status_choice in status_options:
            data_status = status_options[status_choice]
            break
        print("1～4 のいずれかを入力してください.")

    return Goal(
        goal_id=goal_id,
        description=description,
        target=target,
        input_data=input_data,
        task_type=task_type,
        objective=objective,
        data_status=data_status,
    )


def select_method():
    """実行する手法を選択する"""

    print("\n=== 手法の選択 ===")
    print("A: LLM による直接的な仕様導出")
    print("B: GQM に基づく仕様導出")
    print("C: 提案手法（GQM + 仕様分類 + 網羅性検証）")

    while True:
        choice = input("実行する手法（A/B/C）: ").strip().upper()

        if choice in METHODS:
            return choice

        print("A、B、C のいずれかを入力してください.")


def save_result(goal, method_name, result):
    """実験結果を JSON 形式で保存する"""

    OUTPUT_DIR.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    output = {
        "experiment": {
            "timestamp": timestamp,
            "method": method_name,
        },
        "goal": asdict(goal),
        "result": result,
    }

    filename = f"{goal.goal_id}_{method_name}_{timestamp}.json"
    output_path = OUTPUT_DIR / filename

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\n実験結果を保存しました: {output_path}")


def main():
    print("================================")
    print(" 学習データ仕様導出システム")
    print("================================")

    goal = input_goal()
    method_name = select_method()

    print(f"\n手法 {method_name} を実行します.")

    selected_method = METHODS[method_name]
    result = selected_method.run(goal)

    save_result(goal, method_name, result)

    print("\n実験が終了しました.")


if __name__ == "__main__":
    main()
