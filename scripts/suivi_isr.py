"""Ajout au TP : journalise chaque changement de leader ou d'ISR avec l'heure.

Sert a mesurer les temps de bascule et de retour de l'ISR. Lecture seule.
"""
import time
from datetime import datetime
from confluent_kafka.admin import AdminClient

admin = AdminClient({"bootstrap.servers": "localhost:9092,localhost:9094,localhost:9095"})
precedent = None
while True:
    heure = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    try:
        t = admin.list_topics("transactions", timeout=3).topics["transactions"]
        etat = " | ".join(f"P{p} L{i.leader} ISR{sorted(i.isrs)}" for p, i in sorted(t.partitions.items()))
    except Exception as e:
        etat = f"metadonnees indisponibles : {e}"
    if etat != precedent:
        print(heure, etat, flush=True)
        precedent = etat
    time.sleep(0.5)
