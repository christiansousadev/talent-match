import argparse
from pathlib import Path
import httpx


def carregar(cliente, modo):
    for f in sorted(Path("dados/exemplo").iterdir()):
        if f.suffix not in (".docx",".pdf"):
            continue
        doc = cliente.post("/documentos", files={"arquivo": (f.name, f.read_bytes())}).raise_for_status().json()
        if doc["manual"]:
            print(f.name, "Leitura manual")
            continue
        r = cliente.post("/analises", json={"documento":doc["id"],"modo":modo})
        if r.status_code != 200:
            raise RuntimeError(r.text)
        a = cliente.get("/analises/" + r.json()["id"]).json()
        print(f.name, [e["status"] for e in a["evidencias"]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--modo", choices=["regras","semantico"], default="regras")
    with httpx.Client(base_url="http://localhost:8121", timeout=120) as client:
        carregar(client, parser.parse_args().modo)
