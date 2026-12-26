"""老師專屬頁的分享頁：/t/代號/（歡歡 2026-12-26）
LINE、FB 的預覽機器人不執行程式，所以每位老師要有一個寫好標題、敘述、照片的靜態頁；真人打開會直接轉到專屬頁。
資料只用公開的 publicTeachers（審核通過的內容）。用法：python3 share.py 輸出資料夾 publicTeachers.json"""
import hashlib, html, io, json, os, re, subprocess, sys
from PIL import Image, ImageFilter, ImageOps

BASE, PAGE = 'https://b2b.joymusic.online/', 'https://app.joymusic.online/teachers/'
W, H = 1200, 630

def title(t):   # 歡歡指定的格式：姓名｜樂器教學 - joymusic
    k = '・'.join(t.get('inst') or []) or '音樂'
    return f"{t['name']}｜{k if k.endswith('教學') else k + '教學'} - joymusic"

def desc(t):
    s = re.sub(r'\s+', ' ', t.get('tag') or t.get('intro') or '看介紹、看課程，直接線上詢問老師。').strip()
    return s if len(s) <= 100 else s[:99] + '…'

def photo(url):
    m = re.fullmatch(r'https://drive\.google\.com/thumbnail\?id=([\w-]+)&sz=w1200', url or '')
    if not m: return None
    for u in (f'https://lh3.googleusercontent.com/d/{m[1]}=w1200', url):
        try:
            im = Image.open(io.BytesIO(subprocess.run(['curl', '-fsSL', '--retry', '2', '--max-time', '40', '--max-filesize', '15000000', u], check=True, capture_output=True).stdout))
            return card(ImageOps.exif_transpose(im).convert('RGB'))
        except Exception as e: print('照片讀不到，試下一個：', type(e).__name__)
    return None

def card(im):   # 預覽圖是橫的：直式或方形照片整張放中間，兩側用同一張照片模糊補滿，才不會切到臉
    if im.width / im.height >= 1.6: out = ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(.5, .3))
    else:
        out = ImageOps.fit(im, (W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40)); fg = ImageOps.contain(im, (W, H), Image.LANCZOS); out.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    b = io.BytesIO(); out.save(b, 'JPEG', quality=88); return b.getvalue()

def page(t, img):
    e = lambda s: html.escape(s, quote=True); T, D, U, go = e(title(t)), e(desc(t)), f"{BASE}t/{t['slug']}/", f"{PAGE}?t={t['slug']}"
    pic = f'<meta property="og:image" content="{e(img)}"><meta property="og:image:width" content="{W}"><meta property="og:image:height" content="{H}">\n<meta name="twitter:card" content="summary_large_image">' if img else '<meta name="twitter:card" content="summary">'
    return f'''<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>{T}</title><meta name="description" content="{D}">
<meta property="og:type" content="profile"><meta property="og:site_name" content="Joymusic">
<meta property="og:title" content="{T}"><meta property="og:description" content="{D}"><meta property="og:url" content="{U}">
{pic}
<script>location.replace('{go}'+(location.search?'&'+location.search.slice(1):'')+location.hash)</script>
</head><body><p><a href="{go}">打開 {e(t['name'])} 的專屬頁</a></p></body></html>
'''

def main(out, src):
    d = json.load(open(src, encoding='utf-8'))
    if not d.get('ok'): sys.exit('讀不到老師公開資料，這次不發布')
    n = 0
    for t in d['teachers']:
        if not re.fullmatch(r'[a-z][a-z0-9-]{2,23}', t.get('slug') or '') or not t.get('name'): continue
        p = os.path.join(out, 't', t['slug']); os.makedirs(p); b = photo(t.get('photo')); img = ''   # 沒放照片就不放圖，不能用「加入成為老師」的封面
        if b:   # 檔名跟著照片內容變，老師換照片後 LINE／FB 才會抓新的
            f = hashlib.sha256(b).hexdigest()[:10] + '.jpg'; open(os.path.join(p, f), 'wb').write(b); img = f"{BASE}t/{t['slug']}/{f}"
        open(os.path.join(p, 'index.html'), 'w', encoding='utf-8').write(page(t, img)); n += 1
    # 剛審核通過、還沒輪到每小時更新的老師：連結先轉到專屬頁，不會看到找不到網頁
    open(os.path.join(out, '404.html'), 'w', encoding='utf-8').write(f'''<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Joymusic</title>
<script>var m=/^\\/t\\/([a-z][a-z0-9-]{{2,23}})\\/?$/.exec(location.pathname);location.replace(m?'{PAGE}?t='+m[1]:'/')</script></head><body><p><a href="/">回 Joymusic</a></p></body></html>
''')
    print('老師分享頁', n)

if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
