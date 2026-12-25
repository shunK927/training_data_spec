from schemas import (
    Goal,
    Question,
    Metric,
    SpecificationItem,
)

goal = Goal(
    goal_id="G001",
    description="製品画像から正常・異常を分類する",
    target="製品",
    input_data="製品画像",
    task_type="image_classification",
    objective="正常・異常の分類",
    data_status="partially_available",
)

question = Question(
    question_id="Q001",
    goal_id="G001",
    question="正常と異常はどのような基準で区別するか",
    purpose="分類カテゴリとラベル定義を決定する",
    required=True,
)

metric = Metric(
    metric_id="M001",
    question_id="Q001",
    name="異常の判定基準",
    description="製品を異常と判定する具体的な条件",
    answer="表面に一定以上の傷がある場合",
    status="confirmed",
)

specification = SpecificationItem(
    specification_id="S001",
    item="分類カテゴリ",
    purpose="分類対象を明確にする",
    requirement="正常と異常の2種類に分類する",
    value=["正常", "異常"],
    unit=None,
    constraints=[],
    decision_criteria="分類カテゴリが明確に定義されている",
    decision_method="製品の品質基準と照合する",
    status="confirmed",
    reason="分類モデルの正解ラベルを定義するため",
    source_question_ids=["Q001"],
    source_metric_ids=["M001"],
)

print("Goal:")
print(goal)
print("\nQuestion:")
print(question)
print("\nMetric:")
print(metric)
print("\nSpecificationItem:")
print(specification)

print("\nすべてのインスタンスを生成できました.")
