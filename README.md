# TP2 Kafka : pannes sur un cluster de 3 brokers

> Provoquer une puis deux pannes sur un cluster Kafka, observer ce qu'il accepte encore, puis **prouver qu'aucun message confirmé n'a été perdu**.

**Binôme :** KARMAS Hammam et BAZZA Amine  
**Filière :** Master Sécurité IT et Big Data  
**Module :** Big Data & Clusters distribués, Pr. ZILI Hassan  
**Rapport :** [Rapport_TP2_Kafka_KARMAS_BAZZA.pdf](rapport/Rapport_TP2_Kafka_KARMAS_BAZZA.pdf) (page de garde et 3 pages), ou la [version sans page de garde](rapport/Rapport_TP2_Kafka_KARMAS_BAZZA_sans_garde.pdf)

## Résultats en bref

| Situation | Écritures | Lecture | Contrôleurs actifs |
|---|---|---|---|
| 3 brokers | acceptées | normale | 3 sur 3 |
| `kafka-3` arrêté | **acceptées**, aucun échec | normale | 2 sur 3, majorité conservée |
| `kafka-3` et `kafka-2` arrêtés | **refusées**, premier échec après 29 à 31 s | bloquée ou arrêtée au commit | 1 sur 3, quorum perdu |
| Retour des deux brokers | reprise (essai 3) | possible | 3 sur 3, ISR complet en 4 à 7 s |

| `verifier.py` | Essai 1 | Essai 2 | Essai 3 |
|---|---:|---:|---:|
| Script producteur | fourni | fourni | variante |
| Messages dans Kafka | 2670 | 2140 | 3618 |
| Messages confirmés | 2664 | 1998 | 3617 |
| **Confirmés mais absents** | **0** | **0** | **0** |
| Présents mais non confirmés | 6 | 142 | 1 |
| Doublons | 0 | 0 | 0 |
| Cartes sur plusieurs partitions | 0 | 0 | 0 |

L'essai 4, plus court, sert seulement à dater les messages présents mais non confirmés : les 38 ont été créés pendant les 3 secondes autour de l'arrêt de `kafka-2`.

## Architecture

```mermaid
flowchart LR
    P[producteur_tp2.py<br/>acks=all] -->|clé = carte_id| T
    subgraph T[Topic transactions : 6 partitions, réplication 3, min ISR 2]
        K1[kafka-1<br/>broker + contrôleur]
        K2[kafka-2<br/>broker + contrôleur]
        K3[kafka-3<br/>broker + contrôleur]
    end
    T --> C[consommateur.py<br/>groupe controle-montants]
    P -->|identifiants confirmés| F[(confirmes.txt)]
    F --> V[verifier.py]
    T --> V
```

## Organisation du dépôt

```text
.
├── docker-compose.yml        cluster de 3 brokers (repris du cours, partie Kafka)
├── requirements.txt
├── scripts/
│   ├── producteur_tp2.py     script de l'énoncé
│   ├── consommateur.py       script de l'énoncé
│   ├── verifier.py           script de l'énoncé
│   ├── producteur_tp2_variante.py   ajout : un seul réglage de plus (essai 3)
│   ├── suivi_isr.py                 ajout : heure de chaque changement de leader ou d'ISR
│   ├── analyse_non_confirmes.py     ajout : date les messages non confirmés
│   └── env.sh                raccourci k et mise en forme des tableaux
├── captures/                 captures des terminaux, par essai
├── resultats/                sorties texte, journaux et prédictions
└── rapport/                  rapport PDF et ses sources
```

## Reproduire le TP

Prérequis : Docker, Python 3.12 et bash (WSL2 sous Windows).

```bash
# 1. Démarrer le cluster
docker compose --profile kafka up -d

# 2. Préparer Python et le raccourci k
python3 -m venv ~/venv-tp2 && source ~/venv-tp2/bin/activate
pip install -r requirements.txt
source scripts/env.sh

# 3. Créer et décrire le topic
k kafka-topics.sh --create --topic transactions --partitions 6 --replication-factor 3
k kafka-topics.sh --describe --topic transactions
```

Lancer ensuite, dans deux autres terminaux, `python scripts/producteur_tp2.py` et `python scripts/consommateur.py`, attendre une minute, puis :

```bash
docker stop kafka-3            # première panne : attendre 30 s, puis --describe
docker stop kafka-2            # deuxième panne : observer 2 minutes
docker start kafka-2 kafka-3   # retour : attendre l'ISR complet, puis 30 s
# Ctrl+C dans le terminal du producteur, puis :
python scripts/verifier.py
```

Pour l'étape 6, relancer le producteur et trois consommateurs :

```bash
k kafka-consumer-groups.sh --describe --group controle-montants
```

Tout arrêter : `docker compose --profile kafka down`

> `producteur_tp2.py` efface `confirmes.txt` à chaque lancement. Ne pas le relancer entre les étapes 2 et 5.

## Point particulier : l'arrêt du producteur

Pendant la deuxième panne, le script fourni s'est arrêté à chacun de ses trois essais (1, 2 et 4) sur l'erreur fatale `Unable to reconstruct MessageSet`. Quand une partie d'un lot dépasse `delivery.timeout.ms`, le producteur idempotent ne peut plus renvoyer ce lot à l'identique.

La variante ajoute un seul réglage, `batch.num.messages=1` : un lot ne contient qu'un message et ne peut plus expirer en partie. Elle a permis d'observer la reprise des écritures après le retour des brokers. Le script fourni est conservé sans modification, et tous les essais sont publiés.

## Prédictions

Elles ont été enregistrées avec l'heure avant chaque panne de l'essai 1 : [resultats/predictions.md](resultats/predictions.md).
