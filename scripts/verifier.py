import json
from collections import defaultdict
from confluent_kafka import Consumer, TopicPartition, OFFSET_BEGINNING

TOPIC = "transactions"
c = Consumer({"bootstrap.servers": "localhost:9092,localhost:9094,localhost:9095",
              "group.id": "verification", "enable.auto.commit": False})

# Nombre de messages présents dans chaque partition au moment du contrôle
partitions = list(c.list_topics(TOPIC, timeout=10).topics[TOPIC].partitions)
total = 0
for p in partitions:
    debut, fin = c.get_watermark_offsets(TopicPartition(TOPIC, p), timeout=10)
    total += fin - debut

# Relire tout le topic depuis le début
c.assign([TopicPartition(TOPIC, p, OFFSET_BEGINNING) for p in partitions])
ids, partitions_par_carte = [], defaultdict(set)
while len(ids) < total:
    msg = c.poll(1.0)
    if msg is None or msg.error():
        continue
    tx = json.loads(msg.value())
    ids.append(tx["tx_id"])
    partitions_par_carte[tx["carte_id"]].add(msg.partition())
c.close()

confirmes = set(open("confirmes.txt").read().split())
presents = set(ids)
print("messages dans Kafka           :", len(ids))
print("messages confirmés            :", len(confirmes))
print("confirmés mais absents        :", len(confirmes - presents))
print("présents mais non confirmés   :", len(presents - confirmes))
print("doublons                      :", len(ids) - len(presents))
print("cartes sur plusieurs partitions :", sum(len(s) > 1 for s in partitions_par_carte.values()))
