import json
import re
import socket
import sys
import time
import urllib.error
import urllib.request

RETRY_DELAYS = (3, 8, 15)
TRANSIENT_HTTP_CODES = {429, 500, 502, 503, 504}


def is_transient_error(error):
    if isinstance(error, urllib.error.HTTPError):
        return error.code in TRANSIENT_HTTP_CODES
    return isinstance(error, (urllib.error.URLError, TimeoutError, socket.timeout))


def fetch_json(url, timeout=15):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    for attempt in range(len(RETRY_DELAYS) + 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as response:
                return json.loads(response.read().decode('utf-8'))
        except Exception as error:
            if attempt >= len(RETRY_DELAYS) or not is_transient_error(error):
                raise
            delay = RETRY_DELAYS[attempt]
            print(f"Transient quote error for {url} ({error}); retrying in {delay}s...", file=sys.stderr)
            time.sleep(delay)


def fetch_hitokoto():
    data = fetch_json("https://v1.hitokoto.cn/?c=d&c=i&c=k")
    quote = data.get('hitokoto', '')
    if not isinstance(quote, str) or not quote.strip():
        raise ValueError('Hitokoto returned no quote; keeping existing content')
    from_who = data.get('from_who', '')
    from_source = data.get('from', '')

    author_part = []
    if from_who:
        author_part.append(from_who)
    if from_source:
        author_part.append(f"《{from_source}》")

    author_str = " ".join(author_part)
    if author_str:
        return f"> “{quote}”  \n> —— *{author_str}*"
    return f"> “{quote}”"


def fetch_en_quote():
    # Use ZenQuotes for English README
    data = fetch_json("https://zenquotes.io/api/random")
    if not isinstance(data, list) or not data or not isinstance(data[0], dict):
        raise ValueError('ZenQuotes returned no quote; keeping existing content')
    quote, author = data[0].get('q'), data[0].get('a')
    if not isinstance(quote, str) or not quote.strip() or not isinstance(author, str) or not author.strip():
        raise ValueError('ZenQuotes returned incomplete attribution')
    return f"> “{quote}”  \n> —— *{author}*"


def update_readme(file_path, quote_md):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    pattern = r'(<!-- QUOTE:START -->\n).*?(\n<!-- QUOTE:END -->)'
    new_content = re.sub(pattern, lambda m: f"{m.group(1)}{quote_md}{m.group(2)}", content, flags=re.DOTALL)

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)


def main(argv=None):
    args = sys.argv[1:] if argv is None else list(argv)
    skip_on_transient = "--skip-on-transient" in args
    for label, fetcher, target in (
        ("Hitokoto", fetch_hitokoto, "README_CN.md"),
        ("ZenQuotes", fetch_en_quote, "README.md"),
    ):
        try:
            quote_md = fetcher()
            update_readme(target, quote_md)
        except Exception as e:
            if skip_on_transient and is_transient_error(e):
                print(f"::warning::{label} temporarily unavailable ({e}); keeping existing quote in {target}.")
                continue
            print(f"Error: {e}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
