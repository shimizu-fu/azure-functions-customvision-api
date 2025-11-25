import azure.functions as func
import logging
import requests
import json
import os

# 接続情報は環境変数から取得
PREDICTION_KEY = os.environ.get('PREDICTION_KEY')
PREDICTION_URL = os.environ.get('PREDICTION_URL')

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)

# 新しいHTTPトリガー関数を定義
@app.route(route="ImageClassifierApi")
def ImageClassifierApi(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('Python HTTP trigger function processed a request.')

    try:
        # リクエストボディから画像データを取得
        image_data = req.get_body()

        # Custom Vision APIへのリクエストヘッダーを設定
        headers = {
            'Prediction-Key': PREDICTION_KEY,
            'Content-Type': 'application/octet-stream'
        }

        # Custom Vision APIを呼び出し
        response = requests.post(PREDICTION_URL, headers=headers, data=image_data)
        response.raise_for_status() # 400, 500エラーなどを検出

        # 結果をJSONで取得
        result_json = response.json()

        # 結果をHTTPレスポンスとして返す
        return func.HttpResponse(
            json.dumps(result_json, indent=4, ensure_ascii=False), # ensure_ascii=Falseで日本語も対応
            mimetype="application/json",
            status_code=200
        )

    except ValueError:
        return func.HttpResponse(
             "リクエストボディに画像データがありません。",
             status_code=400
        )
    except requests.exceptions.HTTPError as err:
        logging.error(f"Custom Vision API呼び出しエラー: {err}")
        # Custom Vision APIからの具体的なエラーレスポンスをそのまま返す
        error_content = response.text if 'response' in locals() else "Unknown API Error"
        return func.HttpResponse(
             f"Custom Vision APIでエラーが発生しました。詳細: {error_content}",
             status_code=response.status_code if 'response' in locals() else 500
        )
    except Exception as e:
        logging.error(f"予期せぬエラー: {e}")
        return func.HttpResponse(
             "サーバー内部エラーが発生しました。",
             status_code=500
        )