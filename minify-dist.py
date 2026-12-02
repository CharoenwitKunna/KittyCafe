import io
import os
import re

DIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dist')


def css_minify(text):
    out = []
    i = 0
    n = len(text)
    pending = False
    while i < n:
        c = text[i]
        if c == '/' and i + 1 < n and text[i + 1] == '*':
            end = text.find('*/', i + 2)
            i = n if end < 0 else end + 2
            continue
        if c in "'\"":
            if pending:
                out.append(' ')
                pending = False
            quote = c
            out.append(c)
            i += 1
            while i < n:
                out.append(text[i])
                if text[i] == '\\' and i + 1 < n:
                    out.append(text[i + 1])
                    i += 2
                    continue
                if text[i] == quote:
                    i += 1
                    break
                i += 1
            continue
        if c.isspace():
            pending = True
            i += 1
            continue
        if pending:
            nxt = text[i]
            if c not in '{}:;,)' and out and out[-1] not in '(:{' and nxt != '(':
                out.append(' ')
            pending = False
        out.append(c)
        i += 1
    result = ''.join(out)
    while ';}' in result:
        result = result.replace(';}', '}')
    return result.strip()


def js_minify(text):
    out = []
    i = 0
    n = len(text)
    pending = False
    punctuation = '{}()[];,:+-*/%!=<>?&|.'
    while i < n:
        c = text[i]
        if c == '/' and i + 1 < n and text[i + 1] == '/':
            end = text.find('\n', i + 2)
            i = n if end < 0 else end + 1
            continue
        if c == '/' and i + 1 < n and text[i + 1] == '*':
            end = text.find('*/', i + 2)
            i = n if end < 0 else end + 2
            continue
        if c in "'\"`":
            if pending:
                out.append(' ')
                pending = False
            quote = c
            out.append(c)
            i += 1
            while i < n:
                out.append(text[i])
                if text[i] == '\\' and i + 1 < n:
                    out.append(text[i + 1])
                    i += 2
                    continue
                if text[i] == quote:
                    i += 1
                    break
                i += 1
            continue
        if c.isspace():
            pending = True
            i += 1
            continue
        if pending:
            prev = out[-1] if out else ''
            if c not in punctuation and prev not in punctuation:
                out.append(' ')
            pending = False
        out.append(c)
        i += 1
    return ''.join(out).strip()


def html_minify(text):
    blocks = {}

    def stash(match):
        key = '\x00BLOCK%d\x00' % len(blocks)
        tag = match.group(1)
        body = match.group(2)
        blocks[key] = tag + css_minify(body) + '</style>' if tag == '<style>' else tag + js_minify(body) + '</script>'
        return key

    text = re.sub(r'(<style[^>]*>)(.*?)</style>', stash, text, flags=re.S)
    text = re.sub(r'(<script(?![^>]*\bsrc=)[^>]*>)(.*?)</script>', stash, text, flags=re.S)
    text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
    text = re.sub(r'\s*\n\s*', ' ', text)
    text = re.sub(r'[ \t]{2,}', ' ', text)
    text = re.sub(r'>\s+<', '><', text)
    text = re.sub(r'\s+/>', '/>', text)
    text = text.strip()
    for key, value in blocks.items():
        text = text.replace(key, value)
    return text


def minify_file(path):
    with io.open(path, encoding='utf-8') as fh:
        text = fh.read()
    if path.endswith('.css'):
        result = css_minify(text)
    elif path.endswith('.js'):
        result = js_minify(text)
    else:
        result = html_minify(text)
    with io.open(path, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(result)


for entry in os.listdir(DIST):
    path = os.path.join(DIST, entry)
    if os.path.isfile(path) and entry.endswith(('.html', '.css', '.js')):
        minify_file(path)

print('dist minified')
