#!/usr/bin/env bash
# Demostración del APE08 para el video.
# Uso:  ./demo.sh red | cristian | berkeley | lamport | vector | limpiar
# Se ejecuta en la laptop, dentro de ~/Escritorio/APE_SD/APE08_SD

PC1=ape@192.168.56.10; PC2=ape@192.168.56.11; PC3=ape@192.168.56.12

horas()      { for h in $PC1 $PC2 $PC3; do ssh $h 'echo "  $(hostname): $(date +%H:%M:%S)"'; done; }
sincronizar(){ for h in $PC1 $PC2 $PC3; do ssh $h "sudo date -s @$(date +%s.%N)" > /dev/null; done; }
titulo()     { echo; echo "=================== $1 ==================="; }

limpiar() {
  for h in $PC1 $PC2 $PC3; do
    ssh $h "sudo tc qdisc del dev enp0s8 root 2>/dev/null; sudo pkill -f 'cristian_|berkeley_|lamport_|vector_' 2>/dev/null; true"
  done
  sincronizar
  echo "Listo: sin retardos, sin procesos y con las horas sincronizadas."
  horas
}

case "$1" in
  red)
    titulo "FASE 1: RED"
    for o in 10 11 12; do
      echo "Desde $(ssh ape@192.168.56.$o hostname):"
      for d in 10 11 12; do
        echo -n "  -> 192.168.56.$d : "
        ssh ape@192.168.56.$o "ping -c 2 -q 192.168.56.$d | tail -1"
      done
    done
    ;;
  cristian)
    titulo "FASE 2: CRISTIAN"
    ssh $PC2 'sudo date -s "5 minutes ago"' > /dev/null
    ssh $PC3 'sudo date -s "2 minutes"' > /dev/null
    echo "Relojes desincronizados:"; horas
    ssh $PC1 "python3 -u cristian_servidor.py" > /dev/null 2>&1 &
    sleep 2
    ssh $PC2 sudo python3 cristian_cliente.py --aplicar > /tmp/demo_pc2.txt & C2=$!
    ssh $PC3 sudo python3 cristian_cliente.py --aplicar > /tmp/demo_pc3.txt & C3=$!
    wait $C2 $C3; sleep 1
    ssh $PC1 pkill -f cristian_servidor; wait 2>/dev/null
    cat /tmp/demo_pc2.txt /tmp/demo_pc3.txt
    echo "Relojes después de Cristian:"; horas
    ;;
  berkeley)
    titulo "FASE 3: BERKELEY"
    ssh $PC1 'sudo date -s "1 minute ago"' > /dev/null
    ssh $PC2 'sudo date -s "5 minutes"' > /dev/null
    ssh $PC3 'sudo date -s "2 minutes ago"' > /dev/null
    echo "Relojes desincronizados:"; horas
    ssh $PC3 "sudo tc qdisc add dev enp0s8 root netem delay 80ms 20ms"
    for h in $PC2 $PC3; do ssh $h "sudo nohup python3 -u berkeley_esclavo.py --aplicar > berkeley.log 2>&1 &"; done
    sleep 2
    ssh $PC1 sudo python3 berkeley_coordinador.py --aplicar
    sleep 1
    for h in $PC2 $PC3; do ssh $h "sudo pkill -f berkeley_esclavo"; done
    ssh $PC3 "sudo tc qdisc del dev enp0s8 root"
    echo "Relojes después de Berkeley:"; horas
    ;;
  lamport)
    titulo "FASE 4: LAMPORT"
    sincronizar
    for h in $PC1 $PC2 $PC3; do ssh $h "python3 -u lamport_chat.py" > /tmp/demo_$(echo $h | cut -d. -f4).txt & done
    wait
    cat /tmp/demo_10.txt /tmp/demo_11.txt /tmp/demo_12.txt | sort
    ;;
  vector)
    titulo "FASE 5: VECTORES DE TIEMPO"
    sincronizar
    ssh $PC2 "sudo tc qdisc add dev enp0s8 root netem delay 500ms"
    echo "Esperando 15 segundos para que los tres nodos empiecen a la vez..."
    INICIO=$(python3 -c "import time; print(time.time() + 15)")
    for h in $PC1 $PC2 $PC3; do ssh $h "python3 -u vector_reloj.py --inicio $INICIO" > /tmp/demo_v$(echo $h | cut -d. -f4).txt & done
    wait
    ssh $PC2 "sudo tc qdisc del dev enp0s8 root"
    cat /tmp/demo_v10.txt /tmp/demo_v11.txt /tmp/demo_v12.txt | sort
    ;;
  limpiar) limpiar ;;
  *) echo "Uso: ./demo.sh red | cristian | berkeley | lamport | vector | limpiar" ;;
esac
