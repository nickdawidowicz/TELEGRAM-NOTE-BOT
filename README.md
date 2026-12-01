# Bot Telegram do notatek

Bot działa w prywatnej rozmowie. Każdy użytkownik widzi i może usuwać tylko
własne notatki. Baza SQLite powstaje automatycznie jako `notes.sqlite3`
w katalogu uruchomienia. Zmienna `NOTES_DB` pozwala wskazać inną ścieżkę.

## Uruchomienie

1. W Telegramie otwórz [@BotFather](https://t.me/BotFather), wyślij
   `/newbot` i skopiuj otrzymany token. Zachowaj go dla siebie.
2. W katalogu projektu utwórz środowisko Pythona 3.10+ i zainstaluj biblioteki.

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```
3. W Bash wklej token po pierwszym poleceniu i uruchom bota.

   ```bash
   read -rs -p 'Token Telegrama: ' TELEGRAM_BOT_TOKEN
   export TELEGRAM_BOT_TOKEN
   python bot.py
   ```
4. Otwórz prywatną rozmowę z botem i wyślij `/start`.

## Zapisywanie i przeglądanie

| Wiadomość | Działanie |
| --- | --- |
| `/dodaj Pomysł na aplikację` | Zapisuje notatkę z datą i godziną UTC. |
| `/lista` | Pokazuje 10 najnowszych notatek z ich stałymi numerami. |
| `/szukaj POMYSŁ` | Szuka w treści bez rozróżniania wielkości liter, także z polskimi znakami. |
| `/usun 12` | Usuwa własną notatkę o numerze 12. |
| Zwykła wiadomość tekstowa | Zapisuje całą wiadomość jako notatkę. |
| Wiadomość głosowa | Pobiera nagranie z Telegrama i zapisuje polską transkrypcję. |

## Wiadomości głosowe i FFmpeg

Przy pierwszej głosówce faster-whisper pobierze model `base`.
Kolejne transkrypcje używają lokalnej kopii modelu i działają na CPU.
Nagranie jest pobierane z Telegrama do tymczasowego katalogu, który bot
usuwa po transkrypcji.

Standardowa instalacja faster-whisper dekoduje dźwięk przez PyAV z
dołączonymi bibliotekami FFmpeg. Jeżeli potrzebujesz osobnego programu
`ffmpeg` do ręcznego sprawdzania lub konwersji nagrań, na Debianie
i Ubuntu zainstalujesz go poleceniami `sudo apt update` oraz
`sudo apt install ffmpeg`. Na macOS z Homebrew użyj `brew install ffmpeg`.
Sprawdź instalację poleceniem `ffmpeg -version`.
[Dokumentacja faster-whisper](https://github.com/SYSTRAN/faster-whisper#requirements)
