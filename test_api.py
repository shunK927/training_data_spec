from openai import OpenAI
from dotenv import load_dotenv
import os

# .envからAPIキーを読み込む
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("APIキーが設定されていません. '.env'を確認してください.")

# OpenAI APIクライアント
client = OpenAI(api_key=api_key)

# 接続テスト
response = client.responses.create(
    model="gpt-6.1-terra",
    input="API接続テストです. 「API接続成功」と回答してください."
)

print(response.output_text)
