#!/bin/bash

packet_sizes=(64 128 256 512 1024 1518)
initial_pps_values=(800400 712360 406400 233200 119275 81021)
test_duration=60

if [ -z "$1" ]; then
    echo "Enter test name"
    exit 1
fi

file="res_log.txt"
if [[ ! -f $file ]]; then
    touch $file
    echo 100.0 > $file #if del | bc dont work
fi

loss_percent=95

for i in "${!packet_sizes[@]}"; do
    count=0
    pps=${initial_pps_values[$i]}
    while [[ $count -ne 2 ]]; do
        echo "$count"
        if (( $(echo "$(tail -n 1 $file) >= 0.005" | bc) )); then
            count=0
            python3 my_automation_test.py ${packet_sizes[$i]} $pps $test_duration
            pps=$((pps * loss_percent / 100))
        else
            count=$((count+1))
            python3 my_automation_test.py ${packet_sizes[$i]} $pps $test_duration
        fi
    done
done

mv res_log.txt test_result/res_log_$1.txt
