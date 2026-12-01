#!/usr/bin/env python3
"""Read OPL (from `osmium cat -f opl`) on stdin, print the ids the next pass must fetch.

Ways need their nodes (for coordinates); relations need their member ways and nodes.
Output is one id per line in osmium's format: n123, w456.
"""
import sys


def main():
    want = set()
    for line in sys.stdin:
        kind = line[:1]
        if kind not in ('w', 'r'):
            continue
        for field in line.split(' '):
            if kind == 'w' and field.startswith('N'):
                # Nn12,n13,n14 - OPL refs already carry the n prefix
                want.update(ref for ref in field[1:].strip().split(',') if ref)
            elif kind == 'r' and field.startswith('M'):
                # Mw12@outer,n13@,r14@
                for member in field[1:].strip().split(','):
                    ref = member.split('@', 1)[0]
                    if ref[:1] in ('n', 'w'):
                        want.add(ref)
    sys.stdout.write(''.join(f'{i}\n' for i in sorted(want)))
    print(f'{len(want)} ids needed', file=sys.stderr)


if __name__ == '__main__':
    main()
