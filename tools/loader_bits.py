"""The page loader (design C), the chat button (design 3) and the light/dark choice, shared by every builder and by index.html.

head(prefix) goes after the stylesheets; body(prefix) goes first inside <body>.
prefix is the path to the site root: "../" for pages in a folder, "" for index.html.
The loader plays on the first page of a visit and on every refresh: a tiny head script
marks pages reached by clicking around as "ld-seen",
and loader.css hides it on those pages before anything is drawn.
"""

LOADER_CSS_V = "?v=4"
LOADER_JS_V = "?v=2"
CHAT_V = "?v=3"
THEME_V = "?v=5"
# Picks light or dark before the page draws: the visitor's saved choice, else the device setting.
# ?theme=dark or ?theme=light in the address forces one, for review pages.
THEME_JS = '''
  <script>(function(h,t){try{t=(/[?&]theme=(dark|light)/.exec(location.search)||[])[1]||localStorage.mmdaiTheme}catch(e){}if(t==="dark"||(t!=="light"&&matchMedia("(prefers-color-scheme: dark)").matches))h.setAttribute("data-theme","dark")})(document.documentElement)</script>'''


def head(prefix="../"):
    return (f'\n  <link rel="stylesheet" href="{prefix}css/loader.css{LOADER_CSS_V}">'
            f'\n  <link rel="stylesheet" href="{prefix}css/chat-widget.css{CHAT_V}">'
            f'\n  <link rel="stylesheet" href="{prefix}css/theme-dark.css{THEME_V}">'
            + THEME_JS +
            '\n  <script>try{var n=performance.getEntriesByType("navigation")[0];if((sessionStorage.mmdaiLd&&!(n&&n.type==="reload"))||/[?&]menu=open/.test(location.search))document.documentElement.classList.add("ld-seen");'
            'else sessionStorage.mmdaiLd=1}catch(e){}</script>'
            '\n  <noscript><style>body>.ld{display:none}</style></noscript>')


def body(prefix="../"):
    img = f"{prefix}assets/img/"
    return f'''
  <div class="ld ld-c" role="status" aria-label="Loading MMDAI">
    <div class="ld-c-top"><div class="ld-c-logo"><span class="ld-c-ring"><svg viewBox="0 0 64 64" aria-hidden="true"><circle class="ld-track" cx="32" cy="32" r="30"/><circle class="ld-ring" cx="32" cy="32" r="30"/></svg><img src="{img}mmdai-footer-mark.png" alt="" width="30" height="25"></span><img class="ld-c-word" src="{img}mmdai-footer-wordmark.png" alt="MMDAI" width="122" height="26"></div></div>
    <div class="ld-c-bot">
      <div class="ld-c-mid"><p>One team for</p><div class="ld-c-divs"><ul><li>Taxation</li><li>Business consulting</li><li>Software and web</li><li>Coal trading</li><li>Investing</li><li>Broking</li></ul></div></div>
      <span class="ld-c-num" data-count>0</span>
    </div>
  </div>
  <script src="{prefix}js/loader.js{LOADER_JS_V}"></script>
  <script src="{prefix}js/chat-widget.js{CHAT_V}" data-cw-variant="3" data-root="{prefix}" defer></script>'''


HEAD = head()
BODY = body()
