import json, random, time, uuid
from datetime import datetime, timezone
from confluent_kafka import Producer

producteur = Producer({
    "bootstrap.servers": "localhost:9092,localhost:9094,localhost:9095",
    "acks": "all",
    "enable.idempotence": True,
    "delivery.timeout.ms": 30000,      # échec déclaré après 30 s (5 min par défaut)
    "batch.num.messages": 1,           # SEUL AJOUT : un message par lot, un lot ne peut plus expirer en partie
})
VILLES = ["Tanger", "Casablanca", "Rabat", "Fès", "Marrakech", "Agadir"]
stats = {"ok": 0, "erreur": 0}
confirmes = open("confirmes.txt", "w")

def rapport(err, msg):
    if err is None:
        stats["ok"] += 1
        confirmes.write(json.loads(msg.value())["tx_id"] + "\n")
    else:
        stats["erreur"] += 1
        if stats["erreur"] % 20 == 1:              # une ligne toutes les 20 erreurs
            print(datetime.now().strftime("%H:%M:%S"), "échec :", err)

try:
    while True:
        tx = {
            "tx_id": str(uuid.uuid4()),
            "carte_id": f"C{random.randint(1, 500):04d}",
            "ville": random.choice(VILLES),
            "montant": round(random.expovariate(1 / 350), 2),
            "ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        }
        producteur.produce("transactions", key=tx["carte_id"], value=json.dumps(tx), callback=rapport)
        producteur.poll(0)
        time.sleep(0.05)                           # ≈ 20 paiements par seconde
except KeyboardInterrupt:
    producteur.flush(35)
    confirmes.close()
    print(stats)
