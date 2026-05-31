import random
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

import os
TOKEN = os.getenv("BOT_TOKEN")
rooms = {}
called_numbers = {}

# ---------------- CARTELA ----------------

def generate_card():
    nums = random.sample(range(1, 76), 24)

    card = []
    index = 0

    for r in range(5):
        row = []
        for c in range(5):
            if r == 2 and c == 2:
                row.append("FREE")
            else:
                row.append(nums[index])
                index += 1
        card.append(row)

    return card


def mark_card(card, number):
    for r in range(5):
        for c in range(5):
            if card[r][c] == number:
                card[r][c] = "X"
    return card


def check_bingo(card):
    # row check
    for row in card:
        if all(x == "X" or x == "FREE" for x in row):
            return True

    # column check
    for c in range(5):
        if all(card[r][c] == "X" or card[r][c] == "FREE" for r in range(5)):
            return True

    return False


def card_text(card):
    text = "🎫 KARTELA\n\n"
    for row in card:
        for item in row:
            text += f"{str(item):>4}"
        text += "\n"
    return text


# ---------------- COMMANDS ----------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎮 BINGO BOT READY\n\n"
        "/create_room\n"
        "/join ROOM_ID\n"
        "/start_game ROOM_ID\n"
        "/call ROOM_ID"
    )


async def create_room(update: Update, context: ContextTypes.DEFAULT_TYPE):
    room_id = str(random.randint(1000, 9999))

    rooms[room_id] = {"players": []}
    called_numbers[room_id] = []

    await update.message.reply_text(f"✅ Room Created: {room_id}")


async def join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) == 0:
        await update.message.reply_text("Fakkeenya: /join 1234")
        return

    room_id = context.args[0]

    if room_id not in rooms:
        await update.message.reply_text("❌ Room hin jiru")
        return

    user = update.effective_user
    card = generate_card()

    rooms[room_id]["players"].append({
        "id": user.id,
        "name": user.first_name,
        "card": card
    })

    await update.message.reply_text(f"✅ {user.first_name} room {room_id} seente")

    await update.message.reply_text(card_text(card))


async def start_game(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) == 0:
        await update.message.reply_text("Fakkeenya: /start_game 1234")
        return

    room_id = context.args[0]

    if room_id not in rooms:
        await update.message.reply_text("❌ Room hin jiru")
        return

    called_numbers[room_id] = []

    await update.message.reply_text(
        f"🎮 GAME STARTED\nRoom: {room_id}\n\n🎲 Number calling eegalame!"
    )


async def call(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) == 0:
        await update.message.reply_text("Fakkeenya: /call 1234")
        return

    room_id = context.args[0]

    if room_id not in rooms:
        await update.message.reply_text("❌ Room hin jiru")
        return

    if room_id not in called_numbers:
        await update.message.reply_text("❌ Game hin eegalle")
        return

    available = [n for n in range(1, 76) if n not in called_numbers[room_id]]

    if not available:
        await update.message.reply_text("Game dhumeera")
        return

    number = random.choice(available)
    called_numbers[room_id].append(number)

    text = f"🎲 NUMBER: {number}\n\n"

    # update players
    for p in rooms[room_id]["players"]:
        p["card"] = mark_card(p["card"], number)

        text += f"\n👤 {p['name']}\n"
        text += card_text(p["card"])

        if check_bingo(p["card"]):
            text += f"\n🎉 BINGO! Winner: {p['name']}\n"

    await update.message.reply_text(text)


# ---------------- MAIN ----------------

def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("create_room", create_room))
    app.add_handler(CommandHandler("join", join))
    app.add_handler(CommandHandler("start_game", start_game))
    app.add_handler(CommandHandler("call", call))

    print("Bingo Bot Running...")
    app.run_polling()


if __name__ == "__main__":
    main()
