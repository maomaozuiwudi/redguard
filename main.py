"""RedGuard — 跨境合规检测工具"""
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading, os, sys

base = sys._MEIPASS if getattr(sys, 'frozen', False) else os.path.dirname(__file__)
sys.path.insert(0, base)
from engine import generate_report, RULES

# ── 内嵌许可检查 ──
import json, datetime, hashlib
def _get_license():
    key_path = os.path.join(os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else base, 'trial.key')
    today = datetime.date.today()
    if not os.path.exists(key_path):
        data = {'start': today.isoformat(), 'machine': hashlib.sha256(os.environ.get('COMPUTERNAME','').encode()).hexdigest()[:12]}
        try:
            with open(key_path, 'w', encoding='utf-8') as f: json.dump(data, f)
        except: pass
        return True, f'试用已激活 — 剩余 3 天', 3
    try:
        with open(key_path, 'r', encoding='utf-8') as f: data = json.load(f)
        start = datetime.date.fromisoformat(data['start'])
        remaining = max(0, 3 - (today - start).days)
        if remaining <= 0: return False, '试用已到期，请联系客服', 0
        return True, f'试用中 — 剩余 {remaining} 天', remaining
    except: return True, '试用中', 0

COLORS = {
    'bg': '#1a1a2e', 'card': '#16213e', 'accent': '#e94560',
    'accent2': '#f39c12', 'text': '#eaeaea', 'text2': '#a0a0b0',
    'text3': '#6c6c80', 'border': '#2a2a4a', 'input_bg': '#0d1b36',
    'green': '#27ae60', 'orange': '#e67e22', 'red': '#e74c3c',
}
FONT = lambda s=11, b=False: ('Microsoft YaHei UI', s, 'bold' if b else 'normal')

class App:
    def __init__(self, root):
        self.root = root
        self.root.title('RedGuard — 跨境合规检测')
        self.root.geometry('1100x750')
        self.root.minsize(900, 600)
        self.root.configure(bg=COLORS['bg'])
        self._build_ui()

    def _build_ui(self):
        header = tk.Frame(self.root, bg=COLORS['card'], height=50)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        tk.Label(header, text='RedGuard 跨境合规检测', font=FONT(14, True),
                 fg=COLORS['accent2'], bg=COLORS['card']).pack(side=tk.LEFT, padx=15, pady=10)
        tk.Label(header, text='输入产品材质/成分 → 检测各国进口限制 | Redshop卖家专用',
                 font=FONT(9), fg=COLORS['text3'], bg=COLORS['card']).pack(side=tk.LEFT)

        main_area = tk.Frame(self.root, bg=COLORS['bg'])
        main_area.pack(fill=tk.BOTH, expand=True, padx=12, pady=8)

        # ── 左侧输入 ──
        left = tk.Frame(main_area, bg=COLORS['card'], width=400)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=False)
        left.pack_propagate(False)

        padx = 15
        tk.Label(left, text='产品材质/成分', font=FONT(12, True),
                 fg=COLORS['text'], bg=COLORS['card']).pack(anchor='w', padx=padx, pady=(15, 5))
        tk.Label(left, text='输入产品使用的所有原材料（中英文均可）',
                 font=FONT(9), fg=COLORS['text3'], bg=COLORS['card']).pack(anchor='w', padx=padx)

        self.input_text = scrolledtext.ScrolledText(left, font=FONT(10), wrap=tk.WORD,
            bg=COLORS['input_bg'], fg=COLORS['text'], insertbackground=COLORS['accent2'],
            relief='flat', borderwidth=1, padx=10, pady=10, height=6)
        self.input_text.pack(fill=tk.X, padx=padx, pady=(5, 8))
        self.input_text.insert('1.0',
            '真皮 leather, 鳄鱼皮 crocodile, 红木 rosewood, 丝绸 silk\n'
            '手工刺绣，天然植物染料\n'
            '（填写后点击检测）')

        tk.Label(left, text='品类（可选）', font=FONT(10, True),
                 fg=COLORS['text2'], bg=COLORS['card']).pack(anchor='w', padx=padx)
        self.cat_var = tk.StringVar(value='')
        cat_entry = tk.Entry(left, font=FONT(10), bg=COLORS['input_bg'],
            fg=COLORS['text'], relief='flat', insertbackground=COLORS['accent'])
        cat_entry.pack(fill=tk.X, padx=padx, pady=(3, 5))
        cat_entry.insert(0, '例如：手提包 / 家具 / 首饰 / 食品')

        tk.Label(left, text='目标市场', font=FONT(10, True),
                 fg=COLORS['text2'], bg=COLORS['card']).pack(anchor='w', padx=padx, pady=(10, 3))
        markets = {'US': '美国', 'UK': '英国', 'AU': '澳大利亚', 'CA': '加拿大', 'SG': '新加坡', 'MY': '马来西亚', 'EU': '欧盟'}
        self.market_vars = {}
        mkt_frame = tk.Frame(left, bg=COLORS['card'])
        mkt_frame.pack(fill=tk.X, padx=padx)
        for code, name in markets.items():
            var = tk.BooleanVar(value=True)
            self.market_vars[code] = var
            tk.Checkbutton(mkt_frame, text=name, variable=var, font=FONT(9),
                fg=COLORS['text2'], bg=COLORS['card'], selectcolor=COLORS['card'],
                activebackground=COLORS['card']).pack(side=tk.LEFT, padx=(0, 6))

        self.btn = tk.Button(left, text='开始检测', font=FONT(11, True),
            bg=COLORS['accent2'], fg='#000', relief='flat', cursor='hand2',
            padx=20, pady=8, command=self._go)
        self.btn.pack(fill=tk.X, padx=padx, pady=(15, 5))

        lic_ok, lic_msg, _ = _get_license()
        lic_txt = lic_msg if lic_ok else f'⚠ {lic_msg}'
        lic_color = '#27ae60' if lic_ok else '#e74c3c'
        self.status_lbl = tk.Label(left, text=f'{lic_txt} | 规则库: {sum(len(v) for v in RULES.values())}条',
            font=FONT(9), fg=lic_color, bg=COLORS['card'])
        self.status_lbl.pack(padx=padx, pady=(0, 10))

        tk.Label(left, text='合规类别', font=FONT(9, True), fg=COLORS['text2'],
                 bg=COLORS['card']).pack(anchor='w', padx=padx, pady=(5, 2))
        cat_text = tk.Text(left, font=FONT(8), bg=COLORS['card'], fg=COLORS['text3'],
            relief='flat', borderwidth=0, height=10, wrap=tk.WORD)
        cat_text.pack(fill=tk.X, padx=padx, pady=(0, 10))
        cats = '\n'.join(f'  • {c}' for c in RULES.keys())
        cat_text.insert('1.0', f'已覆盖类别:\n{cats}')
        cat_text.config(state=tk.DISABLED)

        # ── 右侧结果 ──
        right = tk.Frame(main_area, bg=COLORS['bg'])
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(8, 0))

        self.result_text = scrolledtext.ScrolledText(right, font=FONT(10), wrap=tk.WORD,
            bg=COLORS['input_bg'], fg=COLORS['text'], relief='flat', borderwidth=1,
            padx=15, pady=15)
        self.result_text.pack(fill=tk.BOTH, expand=True)
        self.result_text.tag_config('severe', foreground='#e74c3c', font=FONT(10, True))
        self.result_text.tag_config('warn', foreground='#e67e22', font=FONT(10, True))
        self.result_text.tag_config('info', foreground='#27ae60')
        self.result_text.tag_config('header', foreground='#f39c12', font=FONT(11, True))
        self.result_text.insert('1.0', '输入产品材质信息后点击「开始检测」')

        self.status_bar = tk.Label(self.root, text='就绪', font=FONT(9),
            fg=COLORS['text3'], bg=COLORS['card'], anchor='w', padx=12, pady=5)
        self.status_bar.pack(fill=tk.X)

    def _go(self):
        text = self.input_text.get('1.0', 'end-1c').strip()
        if not text:
            messagebox.showwarning('提示', '请输入产品材质/成分信息')
            return

        markets = [m for m, v in self.market_vars.items() if v.get()]
        if not markets:
            markets = ['US', 'UK', 'AU', 'CA', 'SG', 'MY', 'EU']

        self.btn.config(state=tk.DISABLED, text='检测中...', bg=COLORS['text3'])
        self.result_text.delete('1.0', tk.END)
        self.result_text.insert('1.0', '检测中...')

        def worker():
            report = generate_report(text, markets)
            self.root.after(0, lambda: self._show(report, markets))

        threading.Thread(target=worker, daemon=True).start()

    def _show(self, report, markets):
        self.result_text.delete('1.0', tk.END)

        r = report
        risk_label = {'严重': '高风险', '注意': '中风险', '一般': '低风险', 'none': '无风险'}
        risk = risk_label.get(r['risk'], '未知')

        out = []
        out.append((f'检测结果: {risk}\n', 'header'))
        out.append((f'检测市场: {", ".join(markets)}\n', ''))
        out.append((f'{"─" * 60}\n', ''))
        out.append((f'{r["summary"]}\n\n', ''))

        if r.get('severe'):
            out.append((f'严重风险 ({len(r["severe"])}项)\n', 'severe'))
            for f in r['severe']:
                out.append((f'  ⛔ {f["keyword"]} [{f["category"]}]\n', 'severe'))
                out.append((f'     {f["info"]}\n\n', ''))

        if r.get('warning'):
            out.append((f'需要注意 ({len(r["warning"])}项)\n', 'warn'))
            for f in r['warning']:
                out.append((f'  ⚠ {f["keyword"]} [{f["category"]}]\n', 'warn'))
                out.append((f'     {f["info"]}\n\n', ''))

        if r.get('info'):
            out.append((f'一般提示 ({len(r["info"])}项)\n', 'info'))
            for f in r['info']:
                out.append((f'  ℹ {f["keyword"]} [{f["category"]}]\n', 'info'))
                out.append((f'     {f["info"]}\n\n', ''))

        if r['risk'] == 'none':
            out.append(('未检测到合规风险。\n\n建议:\n• 确认产品材质不在CITES/受限品类范围内\n• 保留材料来源证明文件\n• 目标市场可能有个别认证要求，建议单独确认\n', 'info'))

        for text, tag in out:
            self.result_text.insert(tk.END, text, tag)

        self.btn.config(state=tk.NORMAL, text='开始检测', bg=COLORS['accent2'])
        self.status_bar.config(text=f'检测完成 — {risk}')
        self.status_lbl.config(text=f'检测完成 | 发现 {len(r["findings"])} 项风险')

def main():
    root = tk.Tk()
    App(root)
    root.mainloop()

if __name__ == '__main__':
    main()
