import argparse
import os
import zipfile
from os.path import basename, dirname, join, splitext


def try_zip_pwd(zip_file, password, save_path, quiet=False):
    try:
        zip_file.extractall(path=save_path, pwd=password.encode('utf-8'))
        print('[+] success, password: %s' % password)
        return True
    except Exception:
        if not quiet:
            print('[-] failed, password: %s' % password)
        return False


def build_parser():
    parser = argparse.ArgumentParser(description='Brute crack a zip file')
    parser.add_argument('-f', dest='zfile', type=str, required=True,
                        help='the zip file path')
    parser.add_argument('-w', dest='pwd_file', type=str, required=True,
                        help='password dictionary file')
    parser.add_argument('-q', dest='quiet', action='store_true',
                        help='only print the matched password')
    return parser


def main():
    args = build_parser().parse_args()
    target_dir = join(dirname(args.zfile), splitext(basename(args.zfile))[0])
    os.makedirs(target_dir, exist_ok=True)
    tried = 0
    with zipfile.ZipFile(args.zfile) as zf, open(args.pwd_file) as f:
        for line in f:
            pwd = line.rstrip('\n')
            tried += 1
            if try_zip_pwd(zf, pwd, target_dir, args.quiet):
                print('[+] total attempts: %d' % tried)
                return 0
    print('[-] all %d candidates failed' % tried)
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
