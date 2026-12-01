"""Bot Telegram do zapisywania notatek tekstowych i głosowych."""

import asyncio
import logging
import os
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

from telegram.error import TelegramError
from telegram.ext import Application, CommandHandler, MessageHandler, filters

import notes

LOGGER = logging.getLogger(__name__)


async def start(update, context):
    await update.message.reply_text(
        "Cześć! Wyślij mi tekst lub wiadomość głosową, a zapiszę notatkę.\n\n"
        "/dodaj tekst — zapisz notatkę\n"
        "/lista — pokaż ostatnie 10 notatek\n"
        "/szukaj słowo — wyszukaj notatki\n"
        "/usun numer — usuń notatkę o podanym numerze"
    )


async def zapisz(update, tekst):
    numer = notes.dodaj(update.effective_user.id, tekst)
    await update.message.reply_text(f"Zapisano notatkę #{numer}.")


async def dodaj(update, context):
    argument = update.message.text.split(maxsplit=1)
    if len(argument) < 2:
        await update.message.reply_text("Użycie: /dodaj tekst")
        return
    await zapisz(update, argument[1].strip())


async def tekst(update, context):
    tresc = update.message.text.strip()
    if tresc:
        await zapisz(update, tresc)


async def pokaz(message, wyniki, pusta_odpowiedz):
    if not wyniki:
        await message.reply_text(pusta_odpowiedz)
        return
    tresc = "\n\n".join(
        f"#{note['id']} · {note['created_at']} UTC\n{note['text']}" for note in wyniki
    )
    # 2000 znaków mieści się w limicie Telegrama także dla tekstu z emoji.
    while len(tresc) > 2000:
        granica = tresc.rfind("\n", 0, 2001)
        if granica <= 0:
            granica = 2000
        await message.reply_text(tresc[:granica])
        tresc = tresc[granica:].lstrip("\n")
    if tresc:
        await message.reply_text(tresc)


async def lista(update, context):
    await pokaz(update.message, notes.lista(update.effective_user.id), "Brak notatek.")


async def szukaj(update, context):
    slowo = " ".join(context.args)
    if not slowo:
        await update.message.reply_text("Użycie: /szukaj słowo")
        return
    await pokaz(
        update.message, notes.szukaj(update.effective_user.id, slowo),
        "Brak pasujących notatek.",
    )


async def usun(update, context):
    try:
        if len(context.args) != 1:
            raise ValueError
        numer = int(context.args[0].removeprefix("#"))
        if not 0 < numer < 2**63:
            raise ValueError
    except ValueError:
        await update.message.reply_text("Użycie: /usun numer, np. /usun 12")
        return
    if notes.usun(update.effective_user.id, numer):
        await update.message.reply_text(f"Usunięto notatkę #{numer}.")
    else:
        await update.message.reply_text(f"Nie masz notatki #{numer}.")


@lru_cache(maxsize=1)
def model_whisper():
    from faster_whisper import WhisperModel

    return WhisperModel("base", device="cpu", compute_type="int8")


def transkrybuj(path):
    segmenty, _ = model_whisper().transcribe(str(path), language="pl", vad_filter=True)
    return " ".join(segment.text.strip() for segment in segmenty if segment.text.strip())


async def glos(update, context):
    message = update.message
    await message.reply_text("Przepisuję nagranie…")
    with TemporaryDirectory() as katalog:
        try:
            plik = await message.voice.get_file()
            path = await plik.download_to_drive(Path(katalog) / "voice.ogg")
        except TelegramError:
            await message.reply_text("Nie udało się pobrać wiadomości głosowej.")
            return
        try:
            transkrypcja = await asyncio.to_thread(transkrybuj, path)
        except Exception:
            LOGGER.exception("Błąd transkrypcji lokalnej")
            await message.reply_text("Nie udało się przepisać nagrania.")
            return
    if transkrypcja:
        await zapisz(update, transkrypcja)
    else:
        await message.reply_text("Nie wykryłem mowy w nagraniu.")


def zbuduj_bota(token):
    application = Application.builder().token(token).build()
    prywatne = filters.ChatType.PRIVATE & filters.UpdateType.MESSAGE
    for komenda, obsluga in (
        ("start", start), ("dodaj", dodaj), ("lista", lista),
        ("szukaj", szukaj), ("usun", usun),
    ):
        application.add_handler(CommandHandler(komenda, obsluga, filters=prywatne))
    application.add_handler(MessageHandler(prywatne & filters.TEXT & ~filters.COMMAND, tekst))
    application.add_handler(MessageHandler(prywatne & filters.VOICE, glos))
    return application


def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("Ustaw zmienną środowiskową TELEGRAM_BOT_TOKEN.")
    logging.basicConfig(level=logging.WARNING)
    notes.inicjalizuj()
    zbuduj_bota(token).run_polling(allowed_updates=["message"])


if __name__ == "__main__":
    main()
