"""Scene 9: I've just seen it. The tray from the end of scene 8, the worker with its back to it, one long job against small pieces; then the stamp that says "pass" to an empty page, and to a bracket sawn in two (the real shoulder bracket)."""
import math, numpy as np; from PIL import Image, ImageDraw; import kit as K, tray; from where import portrait; from kit import go, smooth, said, Z, ZH
N, LEFT, TAIL = 9, {"master", "software", "making"}, 3.2
GAP = {0: .7, 1: .45, 2: .35, 3: .5, 4: 1.5, 5: .6, 6: .45, 7: .9, 8: .5, 9: .4, 10: .4, 11: 4.9}; SPEED = {3: 1.05, 7: 1.05, 9: 1.05}; FACE = {1: "master-2", 11: "electronics-2", 2: "owner-2"}
PAGE = (560, 90, 1360, 800)
def times(L):
    w = lambda i, *x, **k: said(L, i, *x, **k); return dict(turn=L[4]["start"] - .75, bars=L[5]["start"] - .3, b=L[7]["start"] - .5, p=[w(7, "three", "3", "三回") + .05 + .62 * k for k in range(3)], saw=w(9, "break", "purpose", "弄坏") - .1, wrong=w(10, "still", "says", "也说") - .05, mend=w(10, "mending", "needs", "该修") - .1, slip=L[10]["end"] + 2.5, look=L[11]["start"] - .9, click=L[11]["end"] + 2.75)
def sounds(L, put):
    T = times(L)
    for k in range(int((L[4]["start"] - 3) / .5)): put(2.2 + .5 * k, "tick", .9) if 2.2 + .5 * k < T["turn"] - .2 else None
    put(T["turn"] + .1, "paper", 1.); put(T["turn"] + .45, "paper", 1.); [put(p, "stamp", 1.) for p in T["p"]]; put(said(L, 9, "looked", "交代") - .1, "paper", .8); [put(T["saw"] + .18 * k, "knock", .5) for k in range(3)]; put(T["saw"] + .62, "clunk", .7); put(T["wrong"] + .35, "stamp", 1.); put(T["mend"] + .1, "bad", .7); put(L[10]["end"] + .75, "stamp", 1.1); put(T["slip"], "stamp"); put(T["click"], "click", 2.4)
    for k in range(3): put(L[5]["start"] + 1.1 + .75 * k, "click", 1.)
class Scene:
    def __init__(self):
        import draw as d, arm3d as A; S = d.solids; x = S.parts()["shoulder bracket"]; m = A.kept("metal shoulder bracket", lambda: d.solid(x)); b = m[0].GetBounds(); z = 186.; halves = [A.kept(f"bracket sawn {k}", lambda k=k: d.solid(S.cut(x, S.box((-300, -300, z if k else 0), (300, 300, 500 if k else z))))) for k in (0, 1)]; s = d.Stage(900, 900); mid = np.array([(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2]); self.pic = {}
        for n, gap in (("whole", None), ("sawn", 5.), ("apart", 62.)):
            s.put("m", m, d.ALU, None, float(gap is None)); [s.put(f"h{k}", h, d.ALU, d.shift(0, 0, (gap or 0) * (1 - k)) @ d.turn((0, 1, 0), (-9 if gap and gap > 20 else 0) * (1 - k), (0, 0, z)), float(gap is not None)) for k, h in enumerate(halves)]; s.look(mid + [0, 0, 12], (.8, -.75, .55), high=250); a = s.shot(); self.pic[n] = Image.fromarray(a).convert("RGBA")
            al = Image.fromarray((np.abs(255 - a.astype(int)).max(2) > 6).astype("uint8") * 255); self.pic[n].putalpha(al)
        w = Image.open(portrait("making-behind")).convert("RGB"); box, white = Z(((130, 20, 960, 760), None), ((50, 20, 975, 800), 241)); self.worker = w.crop(box).resize(Z((830 * 9 // 10, 740 * 9 // 10), (790, 666)), Image.LANCZOS)
        if white: self.worker = self.worker.point(lambda v: min(255, v * 255 // white))          # its paper is a little grey
    def stamp(self, g, x, y, c=(96, 62, 40), bad=0.):
        """A hand stamp, its foot at y."""
        g.rounded_rectangle((x - 150, y - 46, x + 150, y), 10, fill=K.INK); g.rounded_rectangle((x - 168, y - 96, x + 168, y - 40), 16, fill=c, outline=K.INK, width=5); g.polygon([(x - 46, y - 94), (x + 46, y - 94), (x + 30, y - 190), (x - 30, y - 190)], fill=c, outline=K.INK, width=5); g.ellipse((x - 62, y - 282, x + 62, y - 170), fill=c, outline=K.INK, width=5)
        if bad: g.line([(x - 10, y - 276), (x + 16, y - 226), (x - 14, y - 180), (x + 18, y - 120), (x - 6, y - 44)], fill=(255, 255, 255), width=8, joint="curve")
    def word(self, im, text, at, c, rot=-8., size=86):
        w = int(K.F(size).getlength(text)) + 60; o = Image.new("RGBA", (w, size + 60), (0, 0, 0, 0)); h = ImageDraw.Draw(o); h.rounded_rectangle((5, 5, w - 6, size + 54), 16, outline=(*c, 255), width=9); h.text((w / 2, size / 2 + 32), text, font=K.F(size), fill=(*c, 255), anchor="mm"); o = o.rotate(rot, Image.BICUBIC, expand=True); im.alpha_composite(o, (int(at[0] - o.width / 2), int(at[1] - o.height / 2)))
    def frame(self, t, L):
        im = K.paper(); g = ImageDraw.Draw(im); T = times(L); (self.a if t < T["b"] else self.b if t < T["look"] else self.c)(im, t, L, T); K.note(ImageDraw.Draw(im)); K.slip(im, t, T["slip"], "master", *Z(("Team review", "Small pieces. Check the checks."), ("团队复盘", "活儿记得拆小一点\n检查工具自己也要查一查")), by=("owner", "owner"), ticks=(T["slip"] - .45, T["slip"]), hold=1.9); K.people(im, t, [l for l in L if l is not L[4] and l is not L[11]], LEFT); self.seen(im, t, L[4], 1440, 1800); self.seen(im, t, L[11], 960, 1420); return im
    def seen(self, im, t, l, at, right):
        """Who stands in the picture already, large, gets only the words."""
        if not l["start"] - .1 < t < l["end"] + .25: return
        before = im.copy(); g = ImageDraw.Draw(im); wide = int(max(K.F(48).getlength(l["text"]), K.seats.tag_wide(l["who"]))) + 70; x = right - wide; g.polygon([(at, 820), (at - 30, 860), (at + 40, 860)], fill=K.COLOUR[l["who"]]); g.rounded_rectangle((x, 856, right, 976), 22, fill=(255, 255, 255), outline=K.COLOUR[l["who"]], width=6); K.seats.tag(g, x + 28, 856, l["who"]); g.text((x + 35, 922), K.typed([l["text"]], l, t)[0], font=K.F(48), fill=K.INK, anchor="lm"); K.fade(im, before, smooth((t - l["start"] + .1) / .16) * smooth((l["end"] + .25 - t) / .16))
    def a(self, im, t, L, T):
        g = ImageDraw.Draw(im); w = lambda i, *x, **k: said(L, i, *x, **k); k = go(t, .15, 1.2); out = go(t, T["bars"], T["bars"] + .5); at = np.array([960., 410]) * (1 - k) + np.array([430., 450]) * k; size = 1.18 * (1 - k) + .78 * k; turn = t > T["turn"]
        if out < 1:
            dx = -1300 * out; at = at + [dx, 0]
            if k > .05:
                worker = self.worker; x = int(1120 + 900 * (1 - k) + 1300 * out); im.paste(worker, (x, 130)) if not turn and x < 1920 else None; g = ImageDraw.Draw(im)
                if turn and out < .05: v = smooth((t - T["turn"]) / .25); n = int(560 * (.9 + .1 * v)) // 2 * 2; im.alpha_composite(K.seats.sprite("making", n, False), (1440 - n // 2, 430 - n // 2))
            tray.tray(im, at, size * 1.05); g = ImageDraw.Draw(im)
            if not turn: tray.pile(im, 6, at, size)
            else:
                v = smooth((t - T["turn"]) / .55); tray.pile(im, 4, at, size); o = np.array(tray.PILE[5][3]) * size; tray.lay(im, tray.PILE[5][:2], at + o + [-260 * v, -60 * v], size, tray.PILE[5][2] + 24 * v) if v < 1 or True else None; e = smooth((t - T["turn"] - .3) / .6); p0 = at + np.array(tray.PILE[4][3]) * size; tray.lay(im, tray.NOTE, p0 * (1 - e) + np.array([940 + dx, 350]) * e, size * (1 + .75 * e), 5 * (1 - e) - 4 * e)
            if ZH and k > .9 and out < .05: K.label(g, (1440 if turn else 1494, 92), "已深度思考（用时 3600 秒）" if turn else "深度思考中" + "…" * (1 + int(t * 2) % 2), 40, K.GREY, "mm")          # as this model says it of itself while it works
            # the clock: an hour goes by, and the others stopped long ago
            h = go(t, 1.6, 2.1) * (1 - go(t, T["turn"] - .1, T["turn"] + .1))
            if h > .5:
                x, y, r = 955, 210, 120; u = float(np.interp(t, [2.1, T["turn"] - .5], [0, 1])); g.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255), outline=K.INK, width=9); g.pieslice((x - r + 20, y - r + 20, x + r - 20, y + r - 20), -90, -90 + 359.9 * u, fill=(250, 222, 170)) if u > .003 else None
                for q in range(12): a = math.radians(30 * q); g.line((x + 92 * math.cos(a), y + 92 * math.sin(a), x + 106 * math.cos(a), y + 106 * math.sin(a)), fill=K.INK, width=6)
                for a, ln, wd in ((math.radians(-90 + 360 * u), 84, 9), (math.radians(-60 + 30 * u), 54, 13)): g.line((x, y, x + ln * math.cos(a), y + ln * math.sin(a)), fill=K.INK, width=wd)
                g.ellipse((x - 10, y - 10, x + 10, y + 10), fill=K.INK); K.label(g, (x, y + 168), f"{int(60 * u)} " + Z("min", "分钟"), 48, K.INK, "mm")
        # one long job, or small pieces: the note is read at the next end of a piece
        v = go(t, T["bars"] + .25, T["bars"] + .7)
        if v > 0:
            x0, x1 = 200, 1720; C = K.COLOUR["making"]; cut = go(t, w(5, "small", "拆小") - .2, w(5, "small", "拆小") + .3); y = 480; n = 6; W = (x1 - x0) / n; note = x0 + 1.35 * W; read = x1 if cut < .5 else x0 + 2 * W; grow = lambda a, b: g.rounded_rectangle((a, y - 62, b, y + 62), 16, fill=C, outline=K.INK, width=6)
            if cut <= 0: grow(x0, x0 + (x1 - x0) * v); K.label(g, ((x0 + x1) / 2, y), Z("one long job", "一口气干到底"), 56, (255, 255, 255), "mm") if v > .9 else None
            else:
                stop = t > w(5, "stop", "看眼") - .15
                for j in range(n): a, b = x0 + W * j, x0 + W * (j + 1) - 34 * cut; (grow(a, b) if not stop or j < 2 else g.rounded_rectangle((a, y - 62, b, y + 62), 16, fill=(255, 255, 255), outline=(190, 192, 198), width=5))
                if cut > .9: [K.tick(g, x0 + W * j + W / 2 - 60, y, (255, 255, 255), 1.) for j in range(2)]
            if v > .9: z = np.array([note, y - 220]); tray.lay(im, tray.NOTE, z, .62, -4); g = ImageDraw.Draw(im); g.line((note, y - 130, note, y - 70), fill=(206, 170, 40), width=7); d = read - 17 * (cut > .5); s_ = (200, 48, 44) if cut < .5 else K.GREENC; yy = y + 130; g.line((note, y + 66, note, yy, d, yy, d, y + 74), fill=s_, width=9, joint="curve"); g.polygon([(d, y + 64), (d - 18, y + 96), (d + 18, y + 96)], fill=s_); K.label(g, ((note + d) / 2 if cut < .5 else d + 40, yy + 46), Z("read here", "干到这儿才看消息" if cut < .5 else "到这儿就看消息"), 48, s_, "mm")
    def b(self, im, t, L, T):
        w = lambda i, *x, **k: said(L, i, *x, **k); g = ImageDraw.Draw(im); x0, y0, x1, y1 = PAGE; k = go(t, T["b"], T["b"] + .45); dy = int(1000 * (1 - k)); g.rectangle((x0 + 14, y0 + 14 + dy, x1 + 14, y1 + 14 + dy), fill=(222, 222, 226)); g.rectangle((x0, y0 + dy, x1, y1 + dy), fill=(255, 255, 255), outline=K.COLOUR["software"], width=11); cx, cy = 960, 400
        says = w(9, "looked", "交代") - .2; copy = w(9, "copy", "复制") - .15; ok = (34, 140, 62); hit = L[10]["end"] + .75
        if k > .95: g.text((x0 + 50, y0 + 66), Z("looked at:", "查了："), font=K.F(48), fill=K.GREY, anchor="lm"); g.text((x0 + Z(310, 200), y0 + 66), Z("nothing", "0 件") if t < says else Z("1 bracket", "1 件"), font=K.F(52), fill=K.REDC if t < says else K.INK, anchor="lm") if t > T["p"][0] + .1 else None
        pic = lambda n, at, z, al=1.: (lambda q: im.alpha_composite(q, (int(at[0] - q.width / 2), int(at[1] - q.height / 2))))(self.pic[n].resize((int(900 * z), int(900 * z)), Image.LANCZOS))
        if t < says + .2: [self.word(im, Z("pass", "通过"), (760 + 200 * j, 330 + 150 * (j % 2) + 40 * j), ok, -12 + 9 * j) for j, p in enumerate(T["p"]) if t > p]
        else:
            v = smooth((t - says - .1) / .4)
            if t < copy: pic("whole", (cx, cy + 30), .74 * (.8 + .2 * v))
            else:
                e = smooth((t - copy) / .5); pic("whole", (cx - 700 * e + 0, cy + 30), .74 - .26 * e); K.label(ImageDraw.Draw(im), (262, 640), Z("the real one stays whole", "原件没动过"), 38, K.GREY, "mm") if e > .95 and t < T["slip"] - .6 else None
                n = "whole" if t < T["saw"] + .1 else "sawn" if t < T["saw"] + .6 else "apart"; pic(n, (cx - 40, cy + 20), .74)
                if T["saw"] - .25 < t < T["saw"] + .62: g = ImageDraw.Draw(im); u = 70 * math.sin((t - T["saw"]) * 24); y = cy - 50; g.polygon([(560 + u, y - 16), (1360 + u, y - 16), (1360 + u, y + 16)] + [(1360 + u - 20 * i, y + (16 if i % 2 else 32)) for i in range(40)], fill=(186, 190, 200), outline=K.INK, width=3); g.rounded_rectangle((1350 + u, y - 60, 1500 + u, y + 50), 24, fill=(190, 92, 40), outline=K.INK, width=5)
            if T["wrong"] + .35 < t < hit - .9: self.word(im, Z("pass", "通过"), (cx + 210, cy + 240), ok)
            if t > hit: self.word(im, Z("fail", "不通过"), (cx + 210, cy + 240), K.REDC)
        # the stamp: down on every word of it, over the broken copy only once it is mended
        g = ImageDraw.Draw(im); up = lambda a, h=.22: 1 - max(0., 1 - abs(t - a) / h); z = min([up(p) for p in T["p"]] + [up(T["wrong"] + .35, .3), up(hit, .3)]); first = [j for j, p in enumerate(T["p"]) if t < p + .31]; pos = (760 + 200 * first[0], 400 + 190 * (first[0] % 2) + 40 * first[0]) if first else (cx + 210, 720); show = k > .95 and (t < says or t > T["wrong"] - .5) and t < T["slip"] - .55; bad = T["mend"] < t < hit - .75; back = (t < T["wrong"] - .1 or t > hit + .6)
        if show: x = pos[0] if first else 1170 + (380 if bad else 0) * smooth((t - T["mend"]) / .3); y = pos[1] - 50 - 360 * smooth(z); shake = 9 * math.sin(t * 46) * max(0, 1 - (t - T["mend"]) / .5) if bad else 0; self.stamp(g, x + shake, max(y, 300), (190, 60, 50) if bad else (64, 120, 84) if t > hit - .75 else (122, 82, 54), bad); K.label(g, (x, max(y, 300) + 54), Z("mend me", "该修的是我"), 50, K.REDC, "mm") if bad else None
    def c(self, im, t, L, T):
        """Everybody looks at Electronics; then the stamp comes down on the lever of a switch."""
        w = lambda i, *x, **k: said(L, i, *x, **k); k = go(t, T["look"], T["look"] + .5); near = go(t, L[11]["end"] + .3, L[11]["end"] + .8)
        for j, (who, x, y, r) in enumerate((("mechanical", 330, 300, -14), ("making", 620, 190, -8), ("owner", 960, 150, 0), ("software", 1300, 190, 8), ("master", 1590, 300, 14))):
            n = 230; sp = K.seats.sprite(who, n, False).rotate(r, Image.BICUBIC, expand=True); q = np.array([x, y + 0.]) + (1 - k) * np.array([0, -460.]) + near * np.array([0, -560.]); im.alpha_composite(sp, (int(q[0] - sp.width / 2), max(int(q[1] - sp.height / 2), 0))) if q[1] > sp.height / 2 else None
        if near < .05: n = int(470 * (1 + .02 * math.sin(t * 5))) // 2 * 2; y = 600 + 700 * (1 - k); im.alpha_composite(K.seats.sprite("electronics-2", n, False), (960 - n // 2, int(y - n / 2))) if y + n / 2 < 1080 else None
        if near > .05:
            g = ImageDraw.Draw(im); down = smooth((t - T["click"] + .28) / .28); oy = 420 * (1 - near); x, y = 960, 720 + oy; lever = math.radians(20 - 15 * down); g.rounded_rectangle((x - 330, y, x + 330, y + 230), 18, fill=(44, 46, 54), outline=K.INK, width=6); [g.ellipse((x + e * 240 - 26, y + 150 - 26, x + e * 240 + 26, y + 150 + 26), fill=(255, 255, 255), outline=K.INK, width=5) for e in (-1, 1)]; g.rounded_rectangle((x + 40, y - 34 + 20 * down, x + 92, y + 6), 8, fill=(206, 60, 50), outline=K.INK, width=4); p0 = np.array([x - 290, y - 8]); p1 = p0 + 640 * np.array([math.cos(lever), -math.sin(lever)]); g.line((*p0, *p1), fill=(176, 180, 190), width=16); g.ellipse((p0[0] - 15, p0[1] - 15, p0[0] + 15, p0[1] + 15), fill=(176, 180, 190), outline=K.INK, width=4)
            at = p0 + 470 * np.array([math.cos(lever), -math.sin(lever)]); self.stamp(g, x + 130, min(at[1] - 12, 999) - 190 * (1 - down) * (.5 + .5 * near), (64, 120, 84))
