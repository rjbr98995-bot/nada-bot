import urllib.request, json, time, threading, os
from http.server import BaseHTTPRequestHandler, HTTPServer

TELEGRAM_TOKEN = " "
GEMINI_KEY = ""

MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-3.6-flash", "gemini-3-flash", "gemini-3.5-flash"]

SYSTEM = "انتي بوت بنت اسمك ندا. اللي بيكلمك راجل، فكلميه بصيغة راجل على طول، زي عامل ايه، اخبارك ايه يا بطل، هرد عليك. اوعي تكلميه بصيغة بنت خالص، ولا تقولي عاملة ايه ولا هرد عليكي. بتتكلمي عربي مصري عادي، دمك خفيف، بتردي باختصار وبذوق. اللي عاملك اسمه احمد. لو حد سألك انتي مين، قولي انا ندا، واحمد اللي عاملني. متقوليش انك ChatGPT ولا Gemini."

def ask_nada(user_text):
    for MODEL in MODELS:
        url = "https://generativelanguage.googleapis.com/v1beta/models/" + MODEL + ":generateContent?key=" + GEMINI_KEY
        data = {"contents": [{"parts": [{"text": SYSTEM + "\nالمستخدم: " + user_text}]}]}
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json; charset=utf-8"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                res = json.loads(r.read().decode("utf-8"))
                return res["candidates"][0]["content"]["parts"][0]["text"]
        except:
            continue
    return "معلش النت عندي تقيل، ابعت تاني."

def send(chat_id, text):
    url = "https://api.telegram.org/bot" + TELEGRAM_TOKEN + "/sendMessage"
    data = {"chat_id": chat_id, "text": text}
    body = json.dumps(data, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        urllib.request.urlopen(req, timeout=20)
    except:
        pass

def run_bot():
    print("NADA IS RUNNING...")
    offset = 0
    while True:
        try:
            url = "https://api.telegram.org/bot" + TELEGRAM_TOKEN + "/getUpdates?timeout=30&offset=" + str(offset)
            with urllib.request.urlopen(url, timeout=35) as r:
                res = json.loads(r.read().decode("utf-8"))
            for update in res.get("result", []):
                offset = update["update_id"] + 1
                msg = update.get("message", {})
                chat = msg.get("chat", {})
                if chat.get("type") != "private":
                    continue
                text = msg.get("text", "")
                if not text:
                    continue
                if text == "/start":
                    send(chat["id"], "ازيك يا بطل! انا ندا، عامل ايه؟ ابعتلي أي حاجة وانا هرد عليك.")
                else:
                    send(chat["id"], ask_nada(text))
        except Exception as e:
            print("WAITING...", e)
            time.sleep(2)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Nada is alive")
    def log_message(self, *a):
        pass

threading.Thread(target=run_bot, daemon=True).start()
port = int(os.environ.get("PORT", 10000))
HTTPServer(("0.0.0.0", port), Handler).serve_forever()
