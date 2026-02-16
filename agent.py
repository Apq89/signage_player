
import requests
import os
import subprocess
import json
from pathlib import Path

SERVER = "http://127.0.0.1:8000"
MEDIA_DIR = "media"
CONFIG_FILE = Path("player_config.json")

os.makedirs(MEDIA_DIR, exist_ok=True)


def get_or_create_player_id():
    if CONFIG_FILE.exists():
        cfg = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        pid = (cfg.get("player_id") or "").strip()
        if pid:
            return pid

    print("\n=== CONFIGURAÇÃO INICIAL DO PLAYER ===")
    while True:
        pid = input("Introduz o PLAYER ID (ex: FARO-001): ").strip()
        if pid:
            break
        print("⚠️ O ID não pode estar vazio.")

    CONFIG_FILE.write_text(
        json.dumps({"player_id": pid}, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )
    print(f"✅ Guardado em {CONFIG_FILE.resolve()}\n")
    return pid


PLAYER_ID = get_or_create_player_id()


def register_player():
    try:
        requests.post(f"{SERVER}/api/players/register", json={
            "player_id": PLAYER_ID,
            "location": "Laboratório"
        }, timeout=5)
        print(f"✅ Registado no server como {PLAYER_ID}")
    except Exception as e:
        print("⚠️ Register falhou:", e)


def sync_media():
    print("Syncing media...")

    try:
        manifest = requests.get(f"{SERVER}/manifest", timeout=10).json()
    except Exception as e:
        print("⚠️ Erro ao obter manifest:", e)
        return

    if "playlist" not in manifest:
        print("⚠️ Manifest inválido:", manifest)
        return

    for item in manifest["playlist"]:
        file = item["file"]
        path = os.path.join(MEDIA_DIR, file)

        if not os.path.exists(path):
            print(f"Downloading {file}")

            try:
                r = requests.get(f"{SERVER}/media/{file}", timeout=60)
                with open(path, "wb") as f:
                    f.write(r.content)
            except Exception as e:
                print("⚠️ Download falhou:", e)


def play_loop():
    while True:
        files = sorted(os.listdir(MEDIA_DIR))

        if not files:
            print("⚠️ Nenhum ficheiro para reproduzir.")
            return

        for file in files:
            path = os.path.join(MEDIA_DIR, file)

            print(f"Playing {file}")

            subprocess.run([
                "mpv",
                "--fullscreen",
                "--no-border",
                "--loop-file=inf",
                "--no-osd-bar",
                "--no-input-default-bindings",
                path
            ])


if __name__ == "__main__":
    register_player()
    sync_media()
    play_loop()
