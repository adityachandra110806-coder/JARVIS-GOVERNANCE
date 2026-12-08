A=$(R newid); B=$(R newid); C=$(R newid); Z=$(R newid); BOOT=$(cat /proc/sys/kernel/random/boot_id)
echo "A=$A B=$B C=$C Z=$Z BOOT=$BOOT" | tee "$EV/rows/P3-DC-ids.txt"
R reset halt
dc "$A" 2> "$EV/rows/P3-DC-RELEASED.err"; echo "rc=$?"; cat "$EV/rows/P3-DC-RELEASED.err"
R show-state | tee "$EV/rows/P3-DC-RELEASED.json"
R write-marker "$A"
dc "$B" 2> "$EV/rows/P3-DC-MARKER.err"; echo "rc=$?"; cat "$EV/rows/P3-DC-MARKER.err"
R show-state | tee "$EV/rows/P3-DC-MARKER.json"
dc "$C" 2> "$EV/rows/P3-DC-NOMARKER.err"; echo "rc=$?"; cat "$EV/rows/P3-DC-NOMARKER.err"
R show-state | tee "$EV/rows/P3-DC-NOMARKER.json"
R reset halt
R write-record "$B"; R write-marker "$Z"
dc "$C" 2> "$EV/rows/P3-DC-STALE.err"; echo "rc=$?"; cat "$EV/rows/P3-DC-STALE.err"
R show-state | tee "$EV/rows/P3-DC-STALE.json"
R reset halt
R write-record "$B"; R write-marker "$B"
dc "$B" 2> "$EV/rows/P3-DC-REUSED.err"; echo "rc=$?"; cat "$EV/rows/P3-DC-REUSED.err"
