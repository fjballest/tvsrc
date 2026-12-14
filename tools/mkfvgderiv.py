#!/usr/bin/env python3
# Derive ICTblocks.txt and FVGS+IFVG+OTE4.txt from FVGS+IFVG+OTE.txt (FVGs+IFVG+OTE5).
#
#   python3 tools/mkfvgderiv.py            (from the tvsrc folder)
#
# Rerun it after every change to FVGS+IFVG+OTE.txt: the two files are generated, never edited by hand.
#
# Markers in FVGS+IFVG+OTE.txt (comments, ignored by TradingView):
#   //#cut T ... //#end   lines removed in derivative T: ote4 (FVGS+IFVG+OTE4), blk (ICTblocks), sw (both)
#   //#T code             line used only in derivative T (the "//#T " prefix is removed there)
# Inputs that a derivative does not show become constants with their default value (or the value given in
# its table below).
import re, sys, os

SRC = "FVGS+IFVG+OTE.txt"

# FVGS+IFVG+OTE4: everything but breakers, mitigation blocks, the Delivery Engine and swing-mode IFVGs
OTE4_KEEP = {"deConf", "deInv", "deMaxInv", "deDead", "deDeadCol"}  # IFVG confirmation and inversion rules
OTE4_DROP = re.compile(r"^(brk\w*|mb\w*|de\w*|ifvgswings|useSwingFilter|showSwing|lblAp)$")
OTE4_SET = {"brkOn": "false", "mbOn": "false", "lblAp": "false"}

# ICTblocks: breakers, mitigation blocks and the Delivery Engine (FVGs / IFVGs computed, not drawn), plus the
# OB mean threshold section of tools/ictblocks-ob.txt (appended as is)
BLK_KEEP = re.compile(r"^(brk\w*|mb\w*|deDisp|deDispType|deStdLen|deStdX|deDispBar|deDispCol|deConf|deInv|"
                      r"deMaxInv|plMode|minfvgIn|maxfvgIn|nqscale)$")
BLK_SET = {"sbOn": "false", "dofp": "false", "dowick": "false", "useOTE": "false", "oteFvg": "false", "showOTEband": "false",
           "showSignals": "false", "showOTEsig": "false", "doifvgalert": "false", "dofvgalert": "false",
           "dowickalert": "false", "fp1m": "false", "oteHtf1": "false", "oteHtf2": "false",
           "deAplus": "false", "deFlag": "false", "showSwing": "false", "ifvgswings": "false",
           "attLvl": "0"}  # no attenuation of the block drawings
BLK_SUBST = [  # (old, new)
    ('G_DE = "Delivery Engine (Nuno)"',
     'G_DE = "Delivery Engine (Nuno): FVGs / IFVGs (not drawn)"'),
]
# ICTblocks has its own breakers and mitigation blocks (from the market structure, no FVG needed): the
# //#cut blk region of the source is replaced by tools/ictblocks-bm.txt at this marker line
BLK_BM = "// @@ictblocks-bm@@"


def calls(s):
    """yield (start, end) of each input.xxx(...) call in s (balanced parentheses, strings skipped)"""
    for m in re.finditer(r"input\.(\w+)\(", s):
        i = m.end()
        depth = 1
        args = []
        a0 = i
        q = None
        while depth:
            c = s[i]
            if q:
                if c == "\\":
                    i += 1
                elif c == q:
                    q = None
            elif c in "\"'":
                q = c
            elif c in "([":
                depth += 1
            elif c in ")]":
                depth -= 1
            elif c == "," and depth == 1:
                args.append(s[a0:i])
                a0 = i + 1
            i += 1
        args.append(s[a0:i - 1])
        yield m.start(), i, m.group(1), args[0].strip()


def constant(stmt, value):
    """input statement -> constant statement (one line)"""
    out = ""
    last = 0
    for a, b, kind, dflt in calls(stmt):
        v = dflt if value is None else value
        if kind == "float" and value is None:
            v = "float(%s)" % v
        out += stmt[last:a] + v
        last = b
    return out + stmt[last:]


def derive(lines, tag, keep, setv, title, header, srctitle="FVGs+IFVG+OTE5"):
    # 1. cuts and derivative-only lines
    res = []
    stack = []  # cut regions can nest: a line is removed when any open region applies
    for ln in lines:
        cut = any(stack)
        m = re.match(r"^//#cut (\w+)\s*$", ln)
        if m:
            stack.append(m.group(1) in (tag, "sw"))
            continue
        if re.match(r"^//#end\s*$", ln):
            stack.pop()
            continue
        m = re.match(r"^//#(\w+) ?(.*)$", ln)
        if m and m.group(1) in ("ote4", "blk", "sw"):
            if (m.group(1) == tag or m.group(1) == "sw") and not cut:
                res.append(m.group(2))
            continue
        if not cut:
            res.append(ln)
    assert not stack, "unclosed cut"
    # 2. inputs: statements at column 0 with input.xxx( and their indented continuation lines
    out = []
    i = 0
    while i < len(res):
        ln = res[i]
        m = re.match(r"^(?:var\s+)?(?:\w+\s+)?(\w+)\s*=.*\binput\.\w+\(", ln)
        if not m:
            out.append(ln)
            i += 1
            continue
        j = i + 1
        while j < len(res) and res[j].startswith(" ") and res[j].strip():
            j += 1
        name = m.group(1)
        if keep(name) and name not in setv:
            out.extend(res[i:j])
        else:
            stmt = " ".join(x.strip() for x in res[i:j])
            out.append(constant(stmt, setv.get(name)))
        i = j
    txt = "\n".join(out)
    # 3. title and header
    a = 'indicator("%s",' % srctitle
    assert txt.count(a) == 1, a
    txt = txt.replace(a, 'indicator("%s",' % title, 1)
    k = txt.index("//@version=6")
    txt = header + txt[k:]
    return txt


def fold(txt):
    """both derivatives have deFlag and deAplus as constants false: bw() keeps only the silver bullet width,
    deAp() (always false) is dropped, its argument would be unused"""
    txt, n = re.subn(r"(?m)^// \[DE\] border width[^\n]*\nmethod bw\(FVG f\) =>\n(?: [^\n]*\n)+",
                     "// [SB] border width: the silver bullet FVG has its own\nmethod bw(FVG f) =>\n"
                     "    f.sb and not f.isfp and not f.isifp ? sbWid : 1\n\n", txt)
    assert n == 1, "bw"
    txt, n = re.subn(r"(?m)^(?:// A\+ for an IFVG[^\n]*\n)?deAp\(int d\) =>\n(?: [^\n]*\n)+", "", txt)
    assert n == 1, "deAp"
    txt = re.sub(r"\bdeAp\([^()]*\)", "false", txt)
    # A+ MSS: never true, so the MSS bars are never set (left in, the dead assignments confuse the compiler)
    txt = re.sub(r"(?m)^    if isMss and false\n(?:        [^\n]*\n)+", "", txt)
    txt = re.sub(r"f\.aplus := deAplus and not na\(deMss(?:Up|Dn)Bar\)[^\n]*", "f.aplus := false // [DE] A+ off", txt)
    txt = re.sub(r"(?m)^var int deMss(?:Up|Dn)Bar = na[^\n]*\n", "", txt)
    assert "deFlag and f.disp" not in txt and not re.search(r"\bdeAp\b|deMss(Up|Dn)Bar", txt)
    return txt


def noOteF(txt):
    """ICTblocks has oteFvg as constant false: drop the OTE-of-the-FVG-leg code (its FVG argument would be unused)"""
    for name in ("oteInit", "oteFvgStep"):
        txt, n = re.subn(r"(?m)^// \[OTEF\][^\n]*\n(?://[^\n]*\n)*method %s\(FVG f\) =>\n(?: [^\n]*\n)+" % name, "", txt)
        assert n == 1, name
    txt, n = re.subn(r"(?m)^ *f\.oteInit\(\) // \[OTEF\]\n", "", txt)
    assert n == 2, "oteInit calls"
    txt, n = re.subn(r"(?m)^( *)else if f\.oteFvgStep\(\)\n(?:\1 [^\n]*\n)+", "", txt)
    assert n == 1, "oteFvgStep call"
    assert not re.search(r"\boteInit\b|\boteFvgStep\b", txt)
    return txt


def noRel(txt):
    """ICTblocks has fltRel as constant false: relSmall() is always false (its FVG argument would be unused)"""
    txt, n = re.subn(r"(?m)^// \[REL\] \"relevant\" filter[^\n]*\nmethod relSmall\(FVG f\) =>\n(?: [^\n]*\n)+", "", txt)
    assert n == 1, "relSmall"
    txt = txt.replace("f.relSmall()", "false")
    assert "relSmall" not in txt
    return txt


def noMidOte(txt):
    """ICTblocks has fltMid and useOTE as constants false: drop the mid-arm FVG search of onSweep (armStart would be
    unused) and oteStep and gStep (always 0, their arguments would be unused)"""
    txt, n = re.subn(r"(?m)^        if fltMid and [^\n]*\n(?:            [^\n]*\n)+", "", txt)
    assert n == 1, "fltMid"
    txt = txt.replace("onSweep(int armStart) =>", "onSweep() =>")
    txt, n = re.subn(r"onSweep\(fs\.st[LH]bar\)", "onSweep()", txt)
    assert n == 2, "onSweep calls"
    txt, n = re.subn(r"(?m)^// call once per bar\. Returns the direction[^\n]*\nmethod oteStep\(OteTrack t\) =>\n(?:(?: [^\n]*)?\n)+?(?=\S)", "", txt)
    assert n == 1, "oteStep"
    txt, n = re.subn(r"g\.t[012]\.oteStep\(\)", "0", txt)
    assert n == 3 and "oteStep" not in txt, "oteStep calls"
    # with oteStep gone gStep never flags: drop it too (its group argument would be unused)
    txt, n = re.subn(r"(?m)^method gStep\(OteGroup g\) =>\n(?:(?: [^\n]*)?\n)+?(?=\S)", "", txt)
    assert n == 1, "gStep"
    txt, n = re.subn(r"\bg(?:Bear|Bull|Sw)\.gStep\(\)", "0", txt)
    assert n == 3 and "gStep" not in txt, "gStep calls"
    return txt


def noApLbl(txt):
    """FVGS+IFVG+OTE4 has lblAp as constant false: drop the ap argument of ifvgTxt (it would be unused)"""
    a = "ifvgTxt(int d, int inv, bool ote, string tags, bool ap, int mbd, bool sb = false) =>"
    assert txt.count(a) == 1, a
    txt = txt.replace(a, "ifvgTxt(int d, int inv, bool ote, string tags, int mbd, bool sb = false) =>")
    txt, n = re.subn(r"(?m)^    if ap and lblAp\n        t \+= \" A\+\"\n", "", txt)
    assert n == 1, "ap and lblAp"
    out = ""
    last = 0
    for m in re.finditer(r"\bifvgTxt\(", txt):
        if txt[m.start() - 1:m.start()] == "\n":
            continue  # the definition
        i = m.end()
        depth = 1
        commas = []
        while depth:
            c = txt[i]
            if c in "([":
                depth += 1
            elif c in ")]":
                depth -= 1
            elif c == "," and depth == 1:
                commas.append(i)
            i += 1
        assert len(commas) in (5, 6), txt[m.start():i]  # 6: with the sb argument
        out += txt[last:commas[3]]  # drop ", ap"
        last = commas[4]
    return out + txt[last:]


def blkInputs(s):
    """ICTblocks only: the block inputs (for tools/ictblocks-bm.txt) replace the breaker and mitigation block
    inputs of the source: one Block settings group, the Breakers and Mitigation blocks groups with their switch
    and colors, and the IFVG settings after them"""
    ifvg = ""
    for n in ("deConf", "deInv", "deMaxInv"):
        m = re.search(r"(?m)^%s = [^\n]*\n(?:    [^\n]*\n)*" % n, s)
        assert m and s.count(m.group(0)) == 1, n
        s = s.replace(m.group(0), "")
        ifvg += m.group(0)
    a = s.index("// Breakers =========\n")
    b = s.index("// Delivery Engine (from Nuno's")
    new = ('// Block settings (breakers and mitigation blocks) =========\n'
           'G_BLK = "Block settings"\n'
           'blkMode = input.string("Last candle", "Zone", options = ["Last candle", "Whole sequence"],\n'
           '    group = G_BLK, inline = "zm", tooltip = "Last candle: the last up-close candle making the "\n'
           '    + "high (bullish block) / down-close candle making the low (bearish block), at the swing or "\n'
           '    + "among the 3 candles before it. Whole sequence: that candle and the consecutive candles of "\n'
           '    + "its color before it. Full candle / Body: the zone spans the high to the low of its "\n'
           '    + "candle(s), or their bodies.")\n'
           'blkPart = input.string("Full candle", "", options = ["Full candle", "Body"], group = G_BLK,\n'
           '    inline = "zm")\n'
           'blkLen = input.int(4, "Swing length / keep", minval = 1, maxval = 20, group = G_BLK,\n'
           '    inline = "zl", tooltip = "Pivot length (bars left and right) of the swing highs and lows; "\n'
           '    + "longer means fewer, bigger swings. Keep: blocks kept per kind and direction (the oldest "\n'
           '    + "one is erased).")\n'
           'blkKeep = input.int(4, "", minval = 1, maxval = 30, group = G_BLK, inline = "zl")\n'
           'blkAge = input.int(0, "Max bars drawn", minval = 0, maxval = 5000, group = G_BLK,\n'
           '    tooltip = "A block is extended bar by bar until a candle closes through its far side (it "\n'
           '    + "failed). With this above 0, it also stops after that many bars. 0: no limit.")\n'
           'blkDraw = input.string("Shadow", "Draw", options = ["Rectangle", "Filled rectangle", "Shadow",\n'
           '    "Segment", "CE segment"], group = G_BLK, inline = "zd", tooltip = "Rectangle: border and "\n'
           '    + "label, no fill. Filled rectangle: with a semi-transparent fill in the block color. "\n'
           '    + "Shadow: a grey transparent rectangle without border. The fill gets stronger once price "\n'
           '    + "comes back into the zone. Segment: only the top of the zone (bullish) / its bottom "\n'
           '    + "(bearish), with the label; where it goes depends on Full candle / Body. CE segment: the "\n'
           '    + "same, at the C.E. (middle) of the zone. Style and width are those of the border, the mid "\n'
           '    + "line and the segment.")\n'
           'blkSty = getstyle(input.string("dashed", "", options = ["solid", "dashed", "dotted"],\n'
           '    group = G_BLK, inline = "zd"))\n'
           'blkW = attW(input.int(1, "width", minval = 1, maxval = 4, group = G_BLK, inline = "zd"))\n'
           'blkFlag = input.bool(false, "Flag candles", group = G_BLK, inline = "zf",\n'
           '    tooltip = "Flag candles: color the block candle(s) (the zone candles) with the block "\n'
           '    + "color; removed together with the block. Mid line: draw the C.E. of the rectangle (grey "\n'
           '    + "with the shadow; not drawn with the segment).")\n'
           'blkCe = input.bool(true, "Mid line (C.E.)", group = G_BLK, inline = "zf")\n'
           'blkLbl = input.string("right", "Label", options = ["right", "left", "center", "top left",\n'
           '    "top right"], group = G_BLK, tooltip = "Where the BRK↑ / BRK↓ / MB↑ / MB↓ label goes in "\n'
           '    + "the rectangle: centered vertically on its right / left side, in the middle, or at a top "\n'
           '    + "corner. With a segment it sits on the segment, on that side.")\n'
           'blkCeSeg = blkDraw == "CE segment"\n'
           'blkSeg = blkDraw == "Segment" or blkCeSeg\n'
           'blkLblH = blkLbl == "left" or blkLbl == "top left" ? text.align_left\n'
           '     : blkLbl == "center" ? text.align_center : text.align_right\n'
           'blkLblV = blkLbl == "top left" or blkLbl == "top right" ? text.align_top : text.align_center\n'
           '// segment: the label goes on the segment (top of a bullish zone, bottom of a bearish one,\n'
           '// middle for the CE segment)\n'
           'blkLblVd(int d) =>\n'
           '    blkCeSeg ? text.align_center : blkSeg ? (d == 1 ? text.align_top : text.align_bottom) : blkLblV\n'
           '// level of the mid line, or of the segment\n'
           'blkY(int d, float hi, float lo) => blkSeg and not blkCeSeg ? (d == 1 ? hi : lo) : (hi + lo) / 2\n\n'
           '// Breakers =========\nG_BRK = "Breakers"\n'
           'brkOn = input.bool(true, "Breakers", group = G_BRK, inline = "bc",\n'
           '    tooltip = "Market structure from the swings. Trend up: the lowest low since the last swing "\n'
           '    + "high taken (the origin of that leg) is the protected low. A close below it turns the "\n'
           '    + "trend down and the down-close candle making that low becomes a bearish breaker "\n'
           '    + "(resistance, BRK↓). Trend down: the highest high since the last swing low taken is the "\n'
           '    + "protected high; a close above it turns the trend up, and the up-close candle making "\n'
           '    + "that high becomes a bullish breaker (support, BRK↑).")\n'
           'brkCol = attB(input.color(color.orange, "↑", group = G_BRK, inline = "bc"))\n'
           'brkColDn = attB(input.color(color.fuchsia, "↓", group = G_BRK, inline = "bc"))\n'
           'brkC(int d) => d == 1 ? brkCol : brkColDn  // color of a bullish / bearish block\n\n'
           '// Mitigation blocks =========\nG_MB = "Mitigation blocks"\n'
           'mbOn = input.bool(true, "Mitigation blocks", group = G_MB, inline = "mc",\n'
           '    tooltip = "While the trend is up, each close above the last swing high (a higher high) "\n'
           '    + "makes the up-close candle making that high a bullish mitigation block (support, MB↑). "\n'
           '    + "While it is down, each close below the last swing low makes the down-close candle "\n'
           '    + "making that low a bearish one (resistance, MB↓). A swing taken against the trend before "\n'
           '    + "the protected level gives none. Breakers and mitigation blocks of both directions stay "\n'
           '    + "drawn until they fail, so in a range both kinds can be live.")\n'
           'mbCol = attB(input.color(color.orange, "↑", group = G_MB, inline = "mc"))\n'
           'mbColDn = attB(input.color(color.fuchsia, "↓", group = G_MB, inline = "mc"))\n'
           'mbC(int d) => d == 1 ? mbCol : mbColDn  // color of a bullish / bearish block\n\n'
           '// IFVG Settings (after the blocks) =========\n' + ifvg + '\n')
    return s[:a] + new + s[b:]


def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")
    src = open(SRC, newline="").read()
    assert "\r" not in src
    lines = src.split("\n")
    note = ("// GENERATED from FVGS+IFVG+OTE.txt by tools/mkfvgderiv.py: do not edit, change FVGS+IFVG+OTE.txt and\n"
            "// rerun the script.\n")
    lic = "\n".join(lines[:2]) + "\n"
    ote4 = derive(lines, "ote4", lambda n: n in OTE4_KEEP or not OTE4_DROP.match(n), OTE4_SET, "FVGs+IFVG+OTE4",
                  lic + note +
                  "// FVGs+IFVG+OTE4: the FVGs+IFVG+OTE5 indicator without the breakers, mitigation blocks and Delivery\n"
                  "// Engine (see ICTblocks; its IFVG confirmation and inversion rules are kept here) and without the\n"
                  "// swing-mode IFVGs (IFVGs are created on a close through the FVG).\n"
                  "// The rest (FVGs, 1PFVGs, wick C.E., filters, IFVGs, OTE, poor liquidity) is the same.\n\n")
    s = derive(lines, "blk", lambda n: bool(BLK_KEEP.match(n)), BLK_SET, "ICTblocks",
               lic + note +
               "// ICTblocks: breakers and mitigation blocks from the market structure (tools/ictblocks-bm.txt),\n"
               "// the Delivery Engine of FVGs+IFVG+OTE5 and an OB mean threshold (tools/ictblocks-ob.txt). The\n"
               "// FVGs and close-mode IFVGs are computed as in FVGs+IFVG+OTE5 but not drawn: use it next to\n"
               "// FVGs+IFVG+OTE4. Delivery Engine: displacement filter of those FVGs, colored displacement\n"
               "// candles, IFVG confirmation and inversion rules.\n\n")
    ote4 = noApLbl(fold(ote4))
    s = noMidOte(noRel(noOteF(fold(s))))
    for a, b in BLK_SUBST:
        assert s.count(a) == 1, a
        s = s.replace(a, b)
    # lnColor keeps its ce argument: the IFVG C.E. lines ([CE] ceBack) use lnColor(true) here too
    s = blkInputs(s)
    m = re.search(r"(?m)^%s[^\n]*$" % re.escape(BLK_BM), s)
    assert m and s.count(BLK_BM) == 1, BLK_BM
    s = s[:m.start()] + open("tools/ictblocks-bm.txt").read().rstrip("\n") + s[m.end():]
    # OB mean threshold (15m, experimental): only in ICTblocks, its own section at the end
    s = s.rstrip("\n") + "\n" + open("tools/ictblocks-ob.txt").read()
    open("FVGS+IFVG+OTE4.txt", "w", newline="").write(ote4)
    open("ICTblocks.txt", "w", newline="").write(s)
    print("FVGS+IFVG+OTE4.txt", ote4.count("\n"), "lines; ICTblocks.txt", s.count("\n"), "lines")


if __name__ == "__main__":
    main()
