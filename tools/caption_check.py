#!/usr/bin/env python3
"""EverLiv pre-scheduling caption check (founders' Dec 7 directive s.2).

Run on every post before it is scheduled or rescheduled in Metricool.
Input: a JSON file (or '-' for stdin) holding either one Metricool post object
(as getScheduledPosts returns it / as sent to createScheduledPost) or a list of them.
Exit 0 = all placements pass; exit 2 = at least one FAIL (do not schedule).

Limits come from platform documentation and EverLiv's observed publishing:
- Threads: 500 CHARACTERS, but each emoji counts as its UTF-8 byte length
  (Threads API docs, Posts > Limitations). Max 5 links. Observed Nov 23 (663
  chars) -> "Media container not created by unknown cause".
- X: 280 weighted characters (twitter-text v3): code points U+0000-U+10FF,
  U+2000-U+200D, U+2010-U+201F, U+2032-U+2037 weigh 1, all others 2; each URL 23;
  an emoji sequence weighs 2.
- Instagram: 2,200 characters (Unicode code points); max 30 hashtags.
- TikTok: 2,200 characters (caption); title 90 characters.
- Facebook: 63,206 characters (practical limit far lower).
- YouTube: title 100 characters, no '<' or '>'; description 5,000 bytes.
- Bluesky: 300 graphemes.
Disclosure (AI presenter standard v2.1, RST-028): posts whose text or UTM shows
brooke_/lena_/sofia_ must carry the native AI flag where the network supports it
through Metricool (IG/FB isAiGenerated, TikTok isAigc, YouTube
isAiGeneratedContent). On Threads and X, where there is no native flag, this
check warns if the caption has no 'AI-generated' wording (the on-screen line must
then carry the disclosure).
"""
import json, re, sys, unicodedata

URL = re.compile(r'https?://\S+')
AI_TAGS = re.compile(r'(brooke_|lena_|sofia_|ai[- ]generated)', re.I)


def is_emoji(cp):
    return (0x1F000 <= cp <= 0x1FAFF or 0x2600 <= cp <= 0x27BF or 0x2B00 <= cp <= 0x2BFF
            or cp in (0x200D, 0xFE0F, 0x20E3) or 0x1F1E6 <= cp <= 0x1F1FF or 0xE0020 <= cp <= 0xE007F)


def threads_len(t):
    """Threads: characters, but emoji code points count as their UTF-8 bytes."""
    return sum(len(ch.encode('utf-8')) if is_emoji(ord(ch)) else 1 for ch in t)


def x_len(t):
    """twitter-text v3 weighting (approximation: emoji sequences counted per code point weight 2, joiners 0)."""
    t = URL.sub('x' * 23, unicodedata.normalize('NFC', t))
    n = 0
    for ch in t:
        cp = ord(ch)
        if cp in (0x200D, 0xFE0F):
            continue
        light = cp <= 0x10FF or 0x2000 <= cp <= 0x200D or 0x2010 <= cp <= 0x201F or 0x2032 <= cp <= 0x2037
        n += 1 if light else 2
    return n


def graphemes(t):
    try:
        import regex
        return len(regex.findall(r'\X', t))
    except ImportError:
        return len(unicodedata.normalize('NFC', t))


def check(post):
    text = post.get('text') or ''
    out = []
    nets = [p.get('network') for p in post.get('providers', [])]
    ai = bool(AI_TAGS.search(text))
    for n in nets:
        res, msg = 'PASS', []
        if n == 'threads':
            c = threads_len(text)
            if c > 500:
                res = 'FAIL'; msg.append(f'{c} Threads-counted chars > 500')
            if len(URL.findall(text)) > 5:
                res = 'FAIL'; msg.append('more than 5 links')
            msg.append(f'{c} Threads-counted chars ({len(text.encode("utf-8"))} bytes)')
            if ai and 'ai-generated' not in text.lower():
                msg.append('WARN: AI presenter post without caption wording (native flag unavailable on Threads)')
        elif n == 'twitter':
            L = x_len(text)
            if L > 280:
                res = 'FAIL'; msg.append(f'{L} weighted chars > 280 (standard account)')
            msg.append(f'{L} weighted chars')
        elif n == 'instagram':
            if len(text) > 2200: res = 'FAIL'; msg.append(f'{len(text)} chars > 2200')
            h = len(re.findall(r'#\w+', text))
            if h > 30: res = 'FAIL'; msg.append(f'{h} hashtags > 30')
            if ai and not (post.get('instagramData') or {}).get('isAiGenerated'):
                res = 'FAIL'; msg.append('AI presenter post: instagramData.isAiGenerated must be true')
        elif n == 'facebook':
            if len(text) > 63206: res = 'FAIL'; msg.append('too long')
        elif n == 'tiktok':
            if len(text) > 2200: res = 'FAIL'; msg.append(f'{len(text)} chars > 2200')
            title = (post.get('tiktokData') or {}).get('title') or ''
            if len(title) > 90: res = 'FAIL'; msg.append(f'title {len(title)} > 90')
            if ai and not (post.get('tiktokData') or {}).get('isAigc'):
                res = 'FAIL'; msg.append('AI presenter post: tiktokData.isAigc must be true')
        elif n == 'youtube':
            yd = post.get('youtubeData') or {}
            title = yd.get('title') or ''
            if not title or len(title) > 100 or '<' in title or '>' in title:
                res = 'FAIL'; msg.append(f'title length {len(title)} (1-100, no < >)')
            if len(text.encode('utf-8')) > 5000: res = 'FAIL'; msg.append('description > 5000 bytes')
            if ai and not yd.get('isAiGeneratedContent'):
                res = 'FAIL'; msg.append('AI presenter post: youtubeData.isAiGeneratedContent must be true')
        elif n == 'bluesky':
            g = graphemes(text)
            if g > 300: res = 'FAIL'; msg.append(f'{g} graphemes > 300')
        out.append((n, res, '; '.join(msg)))
    return out


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else '-'
    data = json.load(sys.stdin if src == '-' else open(src))
    if isinstance(data, dict) and 'data' in data:
        data = data['data']
    posts = data if isinstance(data, list) else [data]
    bad = False
    for p in posts:
        for n, r, m in check(p):
            bad |= r == 'FAIL'
            print(f"{p.get('id', '-')}\t{p.get('uuid', '-')}\t{n}\t{r}\t{m}")
    sys.exit(2 if bad else 0)


if __name__ == '__main__':
    main()
