# Prédictions enregistrées avant chaque panne

Prédictions **proposées à partir du cours**, à relire et à modifier par le binôme.
Elles sont horodatées avant chaque panne et ne sont pas corrigées après coup.

## Panne 1 : arrêt de kafka-3 (écrit le 29/12/2026 à 00:34:16, avant la panne)

1. Les partitions 0 et 3, dont kafka-3 est le leader, passent à un autre membre de leur ISR (kafka-1, réplique suivante dans la liste).
2. L'ISR des 6 partitions passe de 3 à 2 copies : kafka-1 et kafka-2. La liste des répliques reste inchangée.
3. Le producteur ne signale aucun échec : 2 copies à jour suffisent pour min.insync.replicas=2, et les envois en cours sont réessayés.

## Panne 2 : arrêt de kafka-2 (écrit le 29/12/2026 à 00:36:21, avant la panne)

1. Les paiements ne sont plus confirmés : il ne reste qu'une copie à jour, moins que min.insync.replicas=2.
2. Les échecs apparaissent environ 30 secondes après l'arrêt, car delivery.timeout.ms=30000 laisse le producteur réessayer jusque-là.
3. Le consommateur peut encore lire ce qui est déjà écrit sur kafka-1, mais il s'arrête sur une erreur au commit : l'offset est lui aussi une écriture répliquée, soumise au même minimum de 2 copies.
4. Avec 1 contrôleur sur 3, il n'y a plus de majorité (2 sur 3) : aucune nouvelle élection de leader ni mise à jour des métadonnées. Le --describe peut échouer ou montrer un état ancien.
