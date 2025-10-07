import os
import random
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN")

games = {}

def generate_secret():
    digits = list("123456")
    random.shuffle(digits)
    return "".join(digits[:4])

def check_guess(secret, guess):
    exact = sum(s == g for s, g in zip(secret, guess))
    partial = sum(min(secret.count(d), guess.count(d)) for d in set(guess)) - exact
    return exact, partial

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    secret = generate_secret()
    games[user_id] = secret
    await update.message.reply_text(
        "🎯 Bienvenido al juego Mastermind!\nAdivina el código de 4 dígitos (del 1 al 6, sin repetir).\n"
        "Ejemplo: 1234\n¡Buena suerte!"
    )

async def handle_guess(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    guess = update.message.text.strip()
    
    if user_id not in games:
        await update.message.reply_text("Empieza un juego con /start 🎮")
        return
    
    secret = games[user_id]
    if len(guess) != 4 or not guess.isdigit() or len(set(guess)) != 4:
        await update.message.reply_text("❌ Ingresa 4 dígitos distintos (1-6). Ej: 1234")
        return
    
    exact, partial = check_guess(secret, guess)
    if exact == 4:
        await update.message.reply_text(f"🎉 ¡Ganaste! El código era {secret}. Usa /start para jugar de nuevo.")
        del games[user_id]
    else:
        await update.message.reply_text(f"✅ Exactos: {exact} | ⚪ Parciales: {partial}")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Usa /start para comenzar un nuevo juego y envía tu intento (ej: 1234).")

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_command))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_guess))

if __name__ == "__main__":
    print("Bot corriendo...")
    app.run_polling()
