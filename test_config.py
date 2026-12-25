from config import client, MODEL_NAME, generate_response

print("APIクライアント:", client is not None)
print("使用モデル:", MODEL_NAME)

print("\n--- API呼び出しテスト ---")

result = generate_response(
    "機械学習の学習データ仕様とは何か, 簡潔に説明してください."
)

print(result)