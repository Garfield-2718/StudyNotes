#!/usr/bin/env python3
"""为 Markdown 笔记正文/表格/列表中的数字与字母词元添加行内代码标记。

用法:
        python3 wrap_tokens.py 笔记.md [更多文件 or 目录 ...] [--dry-run]

跳过: 标题、加粗、围栏代码块、原有行内代码、链接目标、[TOC]、脚注引用;
保留有序列表序号 (如 "1. ") 不加反引号。
"""

import argparse
import difflib
import re
import sys
from pathlib import Path

FENCE_RE = re.compile(r'^\s{0,3}(`{3,}|~{3,})')
HEADING_RE = re.compile(r'^\s{0,3}#{1,6}(\s|$)')
SETEXT_RE = re.compile(r'^\s{0,3}(?:=+|-+)\s*$')
OL_MARKER_RE = re.compile(r'^(\s*\d{1,9}[.)]\s+)')
LINE_END_RE = re.compile(r'[\r\n]+$')

PROTECTED_RE = re.compile(
        r'(`+)(.+?)\1'            # 原有行内代码
        r'|\*\*.+?\*\*'           # 加粗
        r'|__.+?__'
        r'|\]\([^)]*\)'           # 链接/图片目标
        r'|\]\[[^\]]*\]'          # 引用式链接
        r'|\[\^[^\]]+\]'          # 脚注引用
        r'|\[TOC\]'
        r'|https?://[^\s<>)\]]+'  # 裸链接
)

# 字母/数字词元, 允许 - / . _ 连接 (如 TCP/IP、L2TP-over-UDP、2.6.32)
TOKEN_RE = re.compile(r'[A-Za-z0-9]+(?:[-/._][A-Za-z0-9]+)*')


def wrap_segment(seg):
        return TOKEN_RE.sub(lambda m: '`%s`' % m.group(0), seg)


def process_content(content):
        parts = []
        pos = 0
        for m in PROTECTED_RE.finditer(content):
                parts.append(wrap_segment(content[pos:m.start()]))
                parts.append(m.group(0))
                pos = m.end()
        parts.append(wrap_segment(content[pos:]))
        return ''.join(parts)


def split_line(raw):
        m = LINE_END_RE.search(raw)
        if m:
                return raw[:m.start()], m.group(0)
        return raw, ''


def process_text(text):
        lines = text.splitlines(keepends=True)
        out = []
        fence = None  # (字符, 长度)
        for i, raw in enumerate(lines):
                content, ending = split_line(raw)

                m = FENCE_RE.match(content)
                if fence:
                        ch, length = fence
                        stripped = content.strip()
                        if (m and stripped and set(stripped) == {ch}
                                        and len(stripped) >= length):
                                fence = None
                        out.append(raw)
                        continue
                if m:
                        fence = (m.group(1)[0], len(m.group(1)))
                        out.append(raw)
                        continue

                if HEADING_RE.match(content):
                        out.append(raw)
                        continue

                # setext 标题的文本行
                if (content.strip() and i + 1 < len(lines)
                                and SETEXT_RE.match(split_line(lines[i + 1])[0])):
                        out.append(raw)
                        continue

                prefix = ''
                rest = content
                om = OL_MARKER_RE.match(content)
                if om:
                        prefix, rest = om.group(1), content[om.end():]
                out.append(prefix + process_content(rest) + ending)
        return ''.join(out)


def collect_files(paths):
        files = []
        for p in paths:
                path = Path(p)
                if path.is_dir():
                        files.extend(sorted(path.rglob('*.md')))
                elif path.is_file():
                        files.append(path)
                else:
                        print('跳过不存在的路径: %s' % path, file=sys.stderr)
        return files


def main():
        if hasattr(sys.stdout, 'reconfigure'):
                sys.stdout.reconfigure(encoding='utf-8', errors='replace')
                sys.stderr.reconfigure(encoding='utf-8', errors='replace')
        parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
        parser.add_argument('paths', nargs='+', help='Markdown 文件或目录')
        parser.add_argument('--dry-run', action='store_true',
                            help='只打印差异, 不写回文件')
        args = parser.parse_args()

        changed = 0
        for file in collect_files(args.paths):
                text = file.read_bytes().decode('utf-8')
                new_text = process_text(text)
                if new_text == text:
                        continue
                changed += 1
                if args.dry_run:
                        sys.stdout.writelines(difflib.unified_diff(
                                text.splitlines(keepends=True),
                                new_text.splitlines(keepends=True),
                                fromfile=str(file), tofile=str(file) + ' (new)'))
                else:
                        file.write_bytes(new_text.encode('utf-8'))
                        print('已处理: %s' % file)
        print('共修改 %d 个文件%s' % (changed, ' (dry-run)' if args.dry_run else ''))


if __name__ == '__main__':
        main()