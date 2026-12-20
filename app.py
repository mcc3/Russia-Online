import os
import re
import requests
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024

RANKS = [
    ("Сержант", 3), ("Старший сержант", 4), ("Старшина", 5),
    ("Прапорщик", 6), ("Старший прапорщик", 7),
    ("Младший лейтенант", 8), ("Лейтенант", 9),
    ("Старший лейтенант", 10), ("Капитан", 11),
    ("Майор", 12), ("Подполковник", 13),
]

@app.get("/")
def index():
    return render_template("index.html", ranks=RANKS)

@app.post("/submit")
def submit():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    static = str(data.get("static", "")).strip()
    rank = str(data.get("rank", "")).strip()
    arrests = data.get("arrests")
    events = data.get("events")
    evidence = str(data.get("evidence", "")).strip()

    if not name or len(name) > 70:
        return jsonify(error="Укажи имя (не более 70 символов)."), 400
    if not static or len(static) > 30:
        return jsonify(error="Укажи статик (не более 30 символов)."), 400
    if rank not in {f"{title} — {number} ранг" for title, number in RANKS}:
        return jsonify(error="Выбери звание из списка."), 400

    def valid_count(value):
        return isinstance(value, int) and 0 <= value <= 9999

    if not valid_count(arrests) or not valid_count(events):
        return jsonify(error="Количество арестов и мероприятий должно быть числом от 0 до 9999."), 400

    if evidence:
        if len(evidence) > 500 or not re.match(r"^https://", evidence):
            return jsonify(error="Ссылка должна начинаться с https://."), 400
        if not any(host in evidence.lower() for host in ("drive.google.com", "docs.google.com", "imgur.com")):
            return jsonify(error="Используй ссылку Google Диска или Imgur."), 400

    webhook = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()
    if not webhook.startswith("https://discord.com/api/webhooks/"):
        return jsonify(error="На сервере ещё не настроен Discord Webhook. Обратись к администратору сайта."), 503

    message = (
        "**МИНИСТЕРСТВО ВНУТРЕННИХ ДЕЛ РО | УБОП**\n"
        "**ЕЖЕНЕДЕЛЬНЫЙ ОТЧЁТ**\n"
        f"**Имя:** {name}\n"
        f"**Статик:** {static}\n"
        f"**Звание:** {rank}\n"
        f"**Аресты:** {arrests}\n"
        f"**Мероприятия:** {events}\n"
        f"**Материалы:** {evidence or 'Не приложены'}\n"
        "_Игровая отчётность проекта «Россия Онлайн»_"
    )
    try:
        response = requests.post(webhook, json={"content": message}, timeout=10)
        response.raise_for_status()
    except requests.RequestException:
        app.logger.exception("Discord webhook delivery failed")
        return jsonify(error="Не удалось отправить отчёт в Discord. Попробуй позже."), 502

    return jsonify(ok=True, message="Отчёт отправлен в Discord.")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
