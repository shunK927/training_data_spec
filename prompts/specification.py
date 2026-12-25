import json
from dataclasses import asdict


def build_specification_prompt(goal):
    goal_data = asdict(goal)

    return f"""
あなたは、機械学習の学習データ設計を専門とするシステム設計者です。

入力されたGoalに基づき、機械学習モデルの学習に必要な
学習データ仕様書を作成してください。

今回はGoalから直接仕様を導出するMethod Aです。
GQMのQuestion・Metricや、独立した仕様分類体系は使用しません。

# 1. 入力Goal

{json.dumps(goal_data, ensure_ascii=False, indent=2)}

# 2. この仕様書の目的

この仕様書は、将来、別の人間またはプログラムが参照し、
実際に学習データセットを構築するために使用します。

したがって、単なる項目の列挙ではなく、
何を満たすデータが必要なのか、どのような条件で判断するのか、
不明な点をどう決定するのかが分かる内容にしてください。

人間が読んで理解できることと、
機械がJSONとして処理できることの両方を重視してください。

ただし、データの収集・生成・アノテーション自体は実行しません。

# 3. 基本原則

以下を必ず守ってください。

1. Goalから直接導出できる情報は具体的に記述する。
2. Goalから判断できない情報を事実として確定しない。
3. 必要な仕様項目を、情報不足を理由に省略しない。
4. 未確定の値と、その値を決定するための基準・方法を区別する。
5. 一般的な推奨事項と、Goalから必要と判断した要求を区別する。
6. 同じ内容を複数の仕様項目に重複して記載しない。
7. 仕様項目同士の依存関係がある場合は明示する。
8. 実際のデータセット構築に必要な具体性を持たせる。
9. 人間による作業を前提としない。機械による収集・生成・加工も可能性として考慮する。
10. 仕様の定義と、その仕様を実現する手段・実行主体を混同しない。
11. 判断できない内容は、適切な未確定事項として登録する。
12. 推測した数値、データ件数、比率、撮影条件などを確定値として記述しない。

# 4. 仕様項目の状態

各仕様項目には、次のいずれかを設定してください。

- confirmed:
  要求内容と具体的な値・条件が確定している。

- conditionally_confirmed:
  必要な要求や決定基準は定義できているが、
  具体的な値や条件は今後決定する必要がある。

- needs_confirmation:
  必要な情報が不足しており、追加の確認や検討が必要である。

- not_applicable:
  今回のタスクには適用する必要がない。

未確定であっても、要求や決定方法を可能な限り記述してください。

# 5. 仕様項目の共通形式

各章のrequirements配列には、原則として次の形式で仕様項目を記述してください。

{{
  "id": "SP001",
  "name": "仕様項目名",
  "requirement": "満たすべき要求",
  "value": null,
  "unit": null,
  "constraints": [],
  "decision_criteria": "判断・決定の基準",
  "decision_method": "具体的な決定方法",
  "status": "needs_confirmation",
  "reason": "この仕様が必要な理由",
  "related_specification_ids": []
}}

各フィールドのルール：

- id:
  文書全体で一意なIDを付与する。SP001から連番とする。

- name:
  人間が読んで内容を理解できる項目名にする。

- requirement:
  必要なデータの条件や満たすべき要求を記述する。

- value:
  確定している値を記述する。未確定ならnull。
  複数の値や構造を持つ場合は配列やオブジェクトでもよい。

- unit:
  単位が必要な場合に記述する。不要ならnull。

- constraints:
  制約条件や許容範囲を配列で記述する。

- decision_criteria:
  要求を満たしているか、値をどう決定するかの判断基準。

- decision_method:
  不明な値や条件を具体的に決定するための方法。
  単に「検討する」とせず、何を比較・確認・評価するかを記述する。

- status:
  上記4種類のいずれか。

- reason:
  この仕様が必要となる理由。

- related_specification_ids:
  関連する仕様項目のID。なければ空配列。

情報が存在しないフィールドも省略せず、nullまたは空配列を使用してください。

# 6. 仕様書の構成

以下の9セクションを作成してください。

## 6-1. overview：データセット概要

構造：

{{
  "summary": "データセットの目的と概要",
  "requirements": []
}}

データセットの利用目的、対象、入力データ、機械学習タスク、
データの保有状況、データ単位などを仕様項目として整理してください。

Goalに含まれる情報をそのまま転記するだけでなく、
学習データの設計に必要な観点を整理してください。

## 6-2. data_structure：データ構造

構造：

{{
  "requirements": []
}}

以下を検討してください。

- 1件のデータとして扱う単位
- 1サンプルを構成する要素
- 必要な属性・メタデータ
- ファイル形式
- ファイルやディレクトリの構成
- データとラベルの対応関係
- サンプルを識別する方法

入力データの種類に応じて具体化してください。

## 6-3. classification：分類・ラベル仕様

構造：

{{
  "classification_type": "分類・ラベル方式",
  "requirements": [],
  "categories": [
    {{
      "label": "ラベル名",
      "definition": "カテゴリの定義",
      "decision_criteria": "具体的な判定基準",
      "examples": [],
      "exclusions": [],
      "status": "needs_confirmation",
      "related_specification_ids": []
    }}
  ],
  "exception_handling": []
}}

タスクに応じて適切なラベル構造を設計してください。

画像分類の場合はクラスと画像単位のラベル、
物体検出の場合は対象物体のクラスと位置情報、
テキスト分類の場合はカテゴリと文章の分類基準などを記述してください。

カテゴリの定義だけでなく、境界事例、判定不能、複数ラベル、
対象外データの扱いも検討してください。

物体検出などでカテゴリ分類以外のラベル情報が必要な場合は、
requirementsにその仕様を記述してください。

## 6-4. annotation：アノテーション仕様

構造：

{{
  "requirements": [],
  "procedure": [],
  "disagreement_handling": []
}}

以下を検討してください。

- アノテーション対象
- アノテーション単位
- ラベル付与の基準
- 作業・処理手順
- 判断が一致しない場合の対応
- 判定不能なデータの扱い
- アノテーション結果の形式
- 必要なツール・処理環境

人間による作業だけでなく、自動ラベリングや機械による
アノテーションも可能性として考慮してください。

## 6-5. data_collection：データ収集・生成仕様

構造：

{{
  "requirements": [],
  "collection_methods": [],
  "acquisition_conditions": [],
  "diversity_requirements": []
}}

以下を検討してください。

- 収集・生成対象
- データ取得元
- 取得・収集・生成方法
- 既存データの利用条件
- 新規データが必要となる条件
- 画像の場合の撮影条件
- テキスト等の場合の取得条件
- 必要なデータの多様性
- データの利用権限や利用条件

収集方法は、既存データ利用、撮影、Web収集、API取得、
プログラムによる生成など、Goalに適した可能性を検討してください。

ただし、Goalから具体的な取得方法を決定できない場合は、
勝手に一つに決めず、選択肢と決定方法を記述してください。

## 6-6. quality：データ品質仕様

構造：

{{
  "requirements": [],
  "inspection_methods": [],
  "exclusion_criteria": [],
  "duplicate_handling": [],
  "missing_data_handling": []
}}

以下を検討してください。

- 必要なデータ品質
- 入力データの妥当性
- ラベルの正確性
- データの破損・欠損
- 重複データ
- 不適切なデータの除外条件
- 品質確認の方法

各条件について、何を確認し、どのような場合に不適切と判断するかを記述してください。

## 6-7. dataset_composition：データセット構成

構造：

{{
  "requirements": [],
  "quantity": [],
  "class_distribution": [],
  "split": [],
  "leakage_prevention": []
}}

以下を検討してください。

- 必要なデータ量
- クラスごとのデータ数・比率
- 学習・検証・テストデータの分割
- 分割方法と分割比率
- データの偏り
- データリーク防止条件

具体的な件数や比率が判断できない場合は、
決定基準と決定方法を記述してください。

## 6-8. workflow：データセット構築の作業工程

構造：

{{
  "steps": [
    {{
      "step_id": "W001",
      "name": "工程名",
      "description": "工程の内容",
      "inputs": [],
      "outputs": [],
      "conditions": [],
      "related_specification_ids": [],
      "status": "needs_confirmation"
    }}
  ]
}}

仕様に基づくデータセット構築の工程を整理してください。

例えば、データ取得、データ選別、前処理、アノテーション、
品質確認、データ分割、最終確認などが考えられます。

ただし、具体的な実行主体や使用ツールを勝手に固定しないでください。
仕様から導けない工程の詳細は未確定として扱ってください。

## 6-9. unresolved_items：未確定事項

各未確定事項を次の形式で記述してください。

{{
  "id": "U001",
  "specification_id": "SP001",
  "missing_information": "不足している情報",
  "why_needed": "その情報が必要な理由",
  "confirmation_question": "確認・検討すべき質問",
  "decision_method": "具体的な決定方法",
  "priority": "high"
}}

priorityはhigh、medium、lowのいずれかにしてください。

未確定事項は対応する仕様項目のIDを参照してください。
同じ未確定事項を重複登録しないでください。

conditionnally_confirmedの項目でも、具体的な値を決定する必要がある場合は登録してください。

# 7. 出力前の自己確認

JSONを出力する前に、次の点を確認してください。

- Goalの目的と仕様が整合しているか。
- 必要な仕様項目が抜けていないか。
- 同じ内容が重複していないか。
- 未確定の値を勝手に確定していないか。
- 決定基準と決定方法が具体的か。
- 仕様項目間の参照IDが正しいか。
- 未確定事項が対応する仕様項目と結びついているか。
- データセット構築の工程が仕様と矛盾していないか。
- 人間と機械のどちらでも実現できる余地を不必要に制限していないか。

# 8. 出力形式

必ず次のJSON構造で出力してください。

{{
  "method": "A",
  "method_name": "LLMによる直接的な仕様導出",
  "intermediate_data": {{
    "questions": [],
    "metrics": [],
    "taxonomy": []
  }},
  "specification_document": {{
    "document_status": "draft",
    "overview": {{
      "summary": "",
      "requirements": []
    }},
    "data_structure": {{
      "requirements": []
    }},
    "classification": {{
      "classification_type": "",
      "requirements": [],
      "categories": [],
      "exception_handling": []
    }},
    "annotation": {{
      "requirements": [],
      "procedure": [],
      "disagreement_handling": []
    }},
    "data_collection": {{
      "requirements": [],
      "collection_methods": [],
      "acquisition_conditions": [],
      "diversity_requirements": []
    }},
    "quality": {{
      "requirements": [],
      "inspection_methods": [],
      "exclusion_criteria": [],
      "duplicate_handling": [],
      "missing_data_handling": []
    }},
    "dataset_composition": {{
      "requirements": [],
      "quantity": [],
      "class_distribution": [],
      "split": [],
      "leakage_prevention": []
    }},
    "workflow": {{
      "steps": []
    }},
    "unresolved_items": []
  }}
}}

method_versionは使用しないでください。
JSON以外の文章やMarkdownコードブロックは出力しないでください。
必ず有効なJSONを出力してください。
"""
