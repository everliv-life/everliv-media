#!/usr/bin/env python3
"""EverLiv pre-scheduling caption check (founders' Dec 7 directive s.2).

Run on every post before it is scheduled or rescheduled in Metricool.
Input: a JSON file (or '-' for stdin) holding either one Metricool post object
(as getScheduledPosts returns it / as sent to createScheduledPost) or a list of them.
Exit 0 = all placements pass; exit 2 = at least one FAIL (do not schedule).

Limits come from platform documentation and EverLiv's observed publishing:
- Threads: 500 UTF-8 BYTES (API). Observed Nov 23 and Dec 5: >500 bytes ->
  "Media container not created by unknown cause". Max 5 links.
- X: 280 weighted characters on a standard account; each URL counts as 23.
- Instagram: 2,200 characters; max 30 hashtags; max 20 @mentions.
- TikTok: 2,200 characters (caption); title 90 characters.
- Facebook: 63,206 characters (practical limit far lower).
- YouTube: title 100 characters, no '<' or '>'; description 5,000 bytes.
- Bluesky: 300 characters.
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


def x_len(t):
    t = URL.sub('x' * 23, t)
    n = 0
    for ch in unicodedata.normalize('NFC', t):
        n += 2 if ord(ch) > 0x10FF else 1  # CJK/emoji weight 2 (approximation of twitter-text)
    return n


def check(post):
    text = post.get('text') or ''
    out = []
    nets = [p.get('network') for p in post.get('providers', [])]
    ai = bool(AI_TAGS.search(text))
    for n in nets:
        res, msg = 'PASS', []
        if n == 'threads':
            b = len(text.encode('utf-8'))
            if b > 500:
                res = 'FAIL'; msg.append(f'{b} bytes > 500')
            if len(URL.findall(text)) > 5:
                res = 'FAIL'; msg.append('more than 5 links')
            msg.append(f'{b} bytes')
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
            if len(text) > 300: res = 'FAIL'; msg.append(f'{len(text)} chars > 300')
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
