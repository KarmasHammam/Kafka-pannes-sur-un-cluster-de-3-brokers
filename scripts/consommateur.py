import json
from confluent_kafka import Consumer

c = Consumer({
    "bootstrap.servers": "localhost:9092,localhost:9094,localhost:9095",
    "group.id": "controle-montants",
    "auto.offset.reset": "earliest",
    "enable.auto.commit": False,
})
c.subscribe(["transactions"])
lus = 0
try:
    while True:
        msg = c.poll(1.0)
        if msg is None or msg.error():
            continue
        tx = json.loads(msg.value())
        lus += 1
        if tx["montant"] > 5000:
            print(f"[ALERTE] {tx['carte_id']} : {tx['montant']} MAD à {tx['ville']} "
                  f"(partition {msg.partition()}, offset {msg.offset()})")
        c.commit(message=msg, asynchronous=False)
except KeyboardInterrupt:
    print("messages lus :", lus)
finally:
    c.close()
