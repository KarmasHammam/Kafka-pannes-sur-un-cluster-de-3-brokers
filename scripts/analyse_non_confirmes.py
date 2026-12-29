"""Ajout au TP : quand et où ont été écrits les messages présents mais non confirmés ?

Usage : python scripts/analyse_non_confirmes.py [confirmes.txt]
"""
import json, sys
from collections import Counter
from confluent_kafka import Consumer, TopicPartition, OFFSET_BEGINNING

TOPIC = "transactions"
c = Consumer({"bootstrap.servers": "localhost:9092,localhost:9094,localhost:9095",
              "group.id": "analyse", "enable.auto.commit": False})
parts = list(c.list_topics(TOPIC, timeout=10).topics[TOPIC].partitions)
total = sum(f - d for d, f in (c.get_watermark_offsets(TopicPartition(TOPIC, p), timeout=10) for p in parts))
c.assign([TopicPartition(TOPIC, p, OFFSET_BEGINNING) for p in parts])
confirmes = set(open(sys.argv[1] if len(sys.argv) > 1 else "confirmes.txt").read().split())
lus, orphelins = 0, []
while lus < total:
    m = c.poll(1.0)
    if m is None or m.error():
        continue
    lus += 1
    tx = json.loads(m.value())
    if tx["tx_id"] not in confirmes:
        orphelins.append((tx["ts"], m.partition(), m.offset()))
c.close()
orphelins.sort()
print("présents mais non confirmés :", len(orphelins))
print("par partition               :", dict(sorted(Counter(p for _, p, _ in orphelins).items())))
print("par seconde de création     :", dict(sorted(Counter(t[11:19] for t, _, _ in orphelins).items())))
