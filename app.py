from flask import Flask, request, abort
import time, hmac, hashlib, base64, os
import requests

app = Flask(__name__)

# 環境変数から取得（Renderで設定）
WEBHOOK_SIGNATURE_KEY = os.environ.get('SQUARE_SIGNATURE_KEY')
SECRET_KEY = os.environ.get('TOKEN_SECRET_KEY')
SENDGRID_API_KEY = os.environ.get('SENDGRID_API_KEY')
FROM_EMAIL = os.environ.get('FROM_EMAIL')

@app.route('/')
def index():
    return 'Flask App is running!', 200

@app.route('/webhook', methods=['POST'])
def webhook():
    signature = request.headers.get('x-square-hmacsha256-signature')
    body = request.get_data()
    url = request.url  # full URL

    # Squareの署名検証
    string_to_sign = url + body.decode()
    computed_signature = base64.b64encode(
        hmac.new(
            WEBHOOK_SIGNATURE_KEY.encode(),
            string_to_sign.encode(),
            hashlib.sha256
        ).digest()
    ).decode()

    if not hmac.compare_digest(computed_signature, signature):
        print("❌ Invalid signature!")
        abort(403)

    # 正しいリクエストなので処理を続ける
    data = request.get_json()
    email = data.get('customer_email', 'test@example.com')  # 仮データに注意
    expires = int(time.time()) + 15 * 60  # 15分後

    # トークン生成
    message = f"{email}:{expires}"
    token = hmac.new(SECRET_KEY.encode(), message.encode(), hashlib.sha256).hexdigest()

    # 登録用URLを生成
    register_url = f"https://yourdomain.com/register?token={token}&expires={expires}"

    # メール送信
    send_email(email, register_url)

    return 'Webhook processed successfully.', 200

def send_email(to_email, url):
    subject = "【重要】会員登録リンクのお知らせ"
    content = f"""
こんにちは、

以下のリンクから15分以内に会員登録を行ってください。

{url}

このリンクはセキュリティのため15分後に無効になります。

---

自動送信メールです。
"""
    payload = {
        "personalizations": [
            {
                "to": [{"email": to_email}],
                "subject": subject
            }
        ],
        "from": {"email": FROM_EMAIL},
        "content": [{
            "type": "text/plain",
            "value": content
        }]
    }

    response = requests.post(
        "https://api.sendgrid.com/v3/mail/send",
        headers={
            "Authorization": f"Bearer {SENDGRID_API_KEY}",
            "Content-Type": "application/json"
        },
        json=payload
    )

    if response.status_code != 202:
        print("❌ メール送信失敗:", response.text)
    else:
        print("✅ メール送信成功")

