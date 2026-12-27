#!/usr/bin/env bash
# Checks CPU, memory, disk and processes on a Linux system.
# Prints an alert, and saves it to a log file, if a value is over its limit.
#
# Usage: bash scripts/system_health.sh
# To use another limit: CPU_LIMIT=50 bash scripts/system_health.sh

# Limits (CPU, memory and disk are percentages)
CPU_LIMIT=${CPU_LIMIT:-80}
MEMORY_LIMIT=${MEMORY_LIMIT:-80}
DISK_LIMIT=${DISK_LIMIT:-80}
PROCESS_LIMIT=${PROCESS_LIMIT:-500}

LOG_FILE=system_health.log

# Usage: check <name> <value> <limit>
check() {
    if [ "$2" -gt "$3" ]; then
        echo "$(date '+%Y-%m-%d %H:%M:%S') ALERT: $1 is $2 (limit $3)" | tee -a "$LOG_FILE"
    else
        echo "OK: $1 is $2 (limit $3)"
    fi
}

# Column 15 of vmstat is the idle CPU %, so used = 100 - idle
cpu=$(vmstat 1 2 | tail -1 | awk '{print 100 - $15}')

# Used memory / total memory
memory=$(free | awk '/Mem:/ {printf "%.0f", $3 / $2 * 100}')

# Used space on the main disk, keeping only the digits
disk=$(df --output=pcent / | tail -1 | tr -dc '0-9')

# One line per process
processes=$(ps -e --no-headers | wc -l)

check "CPU usage %" "$cpu" "$CPU_LIMIT"
check "Memory usage %" "$memory" "$MEMORY_LIMIT"
check "Disk usage %" "$disk" "$DISK_LIMIT"
check "Number of processes" "$processes" "$PROCESS_LIMIT"
