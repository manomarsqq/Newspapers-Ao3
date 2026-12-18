"""Check each Work Skin against AO3's own CSS rules, then copy it into its builder page.

    py build.py          check and copy
    py build.py --check  only check

Run it in this folder after changing the *-work-skin.css file. AO3 refuses a skin if even one line breaks
its rules, so the check is a line-by-line port of AO3's filter (lib/css_cleaner.rb and
config/config.yml in github.com/otwcode/otwarchive, read 2026-12-17).
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).parent

SHORTHAND = ("background border column cue flex font layer-background layout-grid list-style margin marker "
             "outline overflow padding page-break pause scrollbar text transform transition").split()
# the plain properties these skins could reasonably use, from SUPPORTED_CSS_PROPERTIES
PROPS = set(("accent-color align-content align-items align-self appearance aspect-ratio bottom box-shadow box-sizing "
             "caption-side clear clip color content cursor direction display empty-cells filter float height hyphens "
             "justify-content left letter-spacing line-break line-height max-height max-width min-height min-width "
             "opacity order orphans position quotes right size table-layout top unicode-bidi user-select vertical-align "
             "visibility white-space widows width word-break word-spacing word-wrap writing-mode z-index").split())

ALPHA = r"[a-z\-]+"
NUM = r"-?\.?\d{1,3}\.?\d{0,3}"
NUM_UNIT = NUM + r"\s*(?:deg|cm|em|ex|in|mm|pc|pt|px|s|%)?\s*,?\s*"
PAREN_NUM = r"\(\s*(?:" + NUM_UNIT + r")+\s*\)"
COLOR = r"#[0-9a-f]{3,6}|" + ALPHA + r"|rgba?" + PAREN_NUM + r"|hsla?" + PAREN_NUM
FUNC = r"(?:scalex?y?|translatex?y?|skewx?y?|rotatex?y?|matrix)" + PAREN_NUM
FILT = r"(?:blur|brightness|contrast|grayscale|hue-rotate|invert|opacity|saturate|sepia)" + PAREN_NUM
VALUE = re.compile(r"(?:(?:" + "|".join([FUNC, COLOR, NUM_UNIT, ALPHA, FILT]) + r"),?\s*)+", re.I)


def ok_value(v):
    return bool(VALUE.fullmatch(v.lower().replace("!important", "").strip()))


def split_tokens(v):
    """Split on spaces and commas that aren't inside brackets, as AO3's tokenizer does."""
    out, depth, cur = [], 0, ""
    for ch in v:
        if ch in " ,\n" and depth == 0:
            if cur:
                out.append(cur)
            cur = ""
            continue
        depth += (ch == "(") - (ch == ")")
        cur += ch
    return out + ([cur] if cur else []) if depth == 0 else [None]


def ok_tokens(v):
    for t in split_tokens(v):
        if t is None:
            return False
        if "gradient" in t:
            m = re.match(r"^[a-z\-]+\((.*)\)$", t, re.S)
            if not m or not ok_tokens(m.group(1)):
                return False
        elif not ok_value(t):
            return False
    return True


def check(css):
    errs = []
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    if "@" in css:
        errs.append("@ rules (@media, @font-face, @keyframes) don't survive on AO3")
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        sel = " ".join(sel.split())
        for d in filter(None, (x.strip() for x in body.split(";"))):
            prop, _, val = (x.strip() for x in d.partition(":"))
            short = any(s in prop for s in SHORTHAND)
            if prop not in PROPS and not short:
                errs.append(f"{sel}: property '{prop}' isn't on AO3's list")
            elif prop == "position" and val == "fixed":
                errs.append(f"{sel}: position: fixed")
            elif prop == "font-family":
                if not all(re.fullmatch(r"'?[a-z0-9\- ]+'?|\"?[a-z0-9\- ]+\"?", f.strip().lower()) for f in val.split(",")):
                    errs.append(f"{sel}: font-family {val}")
            elif prop == "content":
                if not re.fullmatch(r"'[^']*'|\"[^\"]*\"|none", val):
                    errs.append(f"{sel}: content {val}")
            elif prop == "aspect-ratio":
                if not re.fullmatch(ALPHA + "|" + NUM + r"(\s*/\s*" + NUM + ")?", val):
                    errs.append(f"{sel}: aspect-ratio {val}")
            elif not (ok_tokens(val) if short else ok_value(val)):
                errs.append(f"{sel}: value not allowed: {prop}: {val}")
    return errs


def main():
    bad = False
    for skin in sorted(ROOT.glob("*-work-skin.css")):
        name = skin.name
        css = skin.read_text(encoding="utf-8")
        errs = check(css)
        print(f"{name}: {len(css):,} characters, " + ("passes AO3's rules" if not errs else f"{len(errs)} problem(s)"))
        for e in errs:
            print("   ", e)
        bad = bad or bool(errs)
        page = ROOT / "index.html"
        if errs or "--check" in sys.argv or not page.exists():
            continue
        html = page.read_text(encoding="utf-8")
        new = re.sub(r'(<script type="text/plain" id="skin-css">).*?(</script>)',
                     lambda m: m.group(1) + "\n" + css.strip() + "\n" + m.group(2), html, count=1, flags=re.S)
        if new != html:
            page.write_text(new, encoding="utf-8", newline="\n")
            print("    copied into index.html")
    sys.exit(bad)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
