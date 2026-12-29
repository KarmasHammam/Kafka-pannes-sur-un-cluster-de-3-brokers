# A charger dans chaque terminal : source scripts/env.sh
# Raccourci k : lance un outil Kafka dans le conteneur kafka-1, connecté à l'adresse
# interne du cluster (kafka-1:19092). Exemple : k kafka-topics.sh --list
k() { docker exec -it kafka-1 /opt/kafka/bin/$1 --bootstrap-server kafka-1:19092 "${@:2}"; }
# Mise en forme : garde topic, partition, offsets, lag et début de l'identifiant du consommateur
# (stty sane : docker exec -t laisse le terminal en mode brut quand sa sortie passe dans un tube)
propre()   { local t; t=$(cat); sleep 0.5; stty sane </dev/tty; echo "$t" | tr -d '\r' | column -t; }
colonnes() { awk '/^controle|^GROUP/ {print $2,$3,$4,$5,$6,substr($7,1,16)}' | propre; }
membres()  { tr -d '\r' | awk '/^controle|^GROUP/ {print substr($2,1,16),$NF}' | propre; }
