import os
from openai import OpenAI
from dotenv import load_dotenv

# .envから環境変数を読み込む
load_dotenv()

# APIキーの取得
API_KEY = os.getenv("OPENAI_API_KEY")

if not API_KEY:
    raise ValueError(
        "APIキーが設定されていません. '.env'を確認してください."
    )

# OpenAI APIクライアント
client = OpenAI(api_key=API_KEY)

# 使用モデル
MODEL_NAME = "gpt-6.1-terra"

# 共通のAPI呼び出し関数
def generate_response(prompt: str) -> str:
    response = client.responses.create(
        model=MODEL_NAME,
        input=prompt,
        reasoning={
            "effort": "low"
        }
    )

    return response.output_text
