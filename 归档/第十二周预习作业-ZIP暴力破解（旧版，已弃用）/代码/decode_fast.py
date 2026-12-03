import argparse
import os
import zipfile
from os.path import basename, dirname, join, splitext


def build_parser():
    parser = argparse.ArgumentParser(description='Fast brute crack a zip file')
    parser.add_argument('-f', dest='zfile', type=str, required=True,
                        help='the zip file path')
    parser.add_argument('-w', dest='pwd_file', type=str, required=True,
                        help='password dictionary file')
    return parser


def main():
    args = build_parser().parse_args()
    with zipfile.ZipFile(args.zfile) as zf:
        info = min(zf.infolist(), key=lambda i: i.file_size)
        name = info.filename
        tried = 0
        with open(args.pwd_file) as f:
            for line in f:
                pwd = line.rstrip('\n')
                tried += 1
                try:
                    zf.read(name, pwd=pwd.encode('utf-8'))
                except Exception:
                    continue
                print('[+] success, password: %s' % pwd)
                print('[+] total attempts: %d' % tried)
                out = join(dirname(args.zfile), splitext(basename(args.zfile))[0])
                zf.extractall(path=out, pwd=pwd.encode('utf-8'))
                return 0
    print('[-] all %d candidates failed' % tried)
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
