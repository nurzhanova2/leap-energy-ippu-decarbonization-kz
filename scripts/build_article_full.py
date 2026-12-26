"""Assemble the joint article and its supplement from docs/article.

Writes docs/article_full_{ru,en}.md and docs/article_full_supplement_{ru,en}.md.
With --docx it also writes Word drafts to outputs/article/ (needs pandoc and python-docx).

The section files stay the source: edit them, then run this script again.
Reference lists contain only works cited in the text; their data come from docs/references.bib.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs" / "article"
BIB = ROOT / "docs" / "references.bib"
OUT = ROOT / "outputs" / "article"

# (section number, source file) in the order of the article; None starts a chapter heading.
ORDER = [
    ("1.1", "01_introduction"), ("1.2", "01_introduction"), ("1.3", "01_introduction"),
    ("2.1", "02_methods_common"), ("2.2", "02_methods_common"), ("2.3", "03_energy"), ("2.4", "03_energy"),
    ("2.5", "02_methods_common"), ("2.6", "02_methods_common"), ("2.7", "02_methods_common"),
    ("2.8", "02_methods_common"),
    ("3.1", "04_ippu"), ("3.2", "03_energy"), ("3.3", "03_energy"), ("3.4", "03_energy"), ("3.5", "04_ippu"),
    ("3.6", "05_strategy_countries"), ("3.7", "05_strategy_countries"), ("3.8", "06_gap"),
    ("3.9", "07_sensitivity"), ("3.10", "05_strategy_countries"),
]
CHAPTERS = {
    "ru": {"1": "Введение", "2": "Данные и методы", "3": "Результаты"},
    "en": {"1": "Introduction", "2": "Data and methods", "3": "Results"},
}

# bib key -> (names used in the text, year label used in the text).
# Letters are shared by the article and the supplement.
CITE = {
    "zhakiyev2023optimization": (["Zhakiyev et al."], "2023"),
    "zhakiyev2024pypsa": (["Zhakiyev et al."], "2024"),
    "zhakiyev2025forecasting": (["Zhakiyev, Kayisli, et al."], "2025"),
    "demiglio2024risk": (["De Miglio and Bakdolotov"], "2024"),
    "cassetti2023reinforcing": (["Cassetti et al."], "2023"),
    "khamzina2026green": (["Khamzina et al."], "2026"),
    "myhre2013anthropogenic": (["Myhre et al."], "2013"),
    "forster2007changes": (["Forster et al."], "2007"),
    "unfccc2019decision18cma1": (["UNFCCC"], "2019"),
    "heaps2022leap": (["Heaps"], "2022"),
    "kazakhstan2023ndc": (["Government of the Republic of Kazakhstan"], "2023a"),
    "kazakhstan2023powerconcept": (["Government of the Republic of Kazakhstan"], "2023b"),
    "kazakhstan2025gasplan": (["Government of the Republic of Kazakhstan"], "2025a"),
    "kazakhstan2025refining": (["Government of the Republic of Kazakhstan"], "2025b"),
    "kazakhstan2024power": (["Government of the Republic of Kazakhstan"], "2024a"),
    "kazakhstan2024natproject": (["Government of the Republic of Kazakhstan"], "2024b"),
    "kazakhstan2026coal": (["Government of the Republic of Kazakhstan"], "2026a"),
    "kazakhstan2026gas": (["Government of the Republic of Kazakhstan"], "2026b"),
    "kazakhstan2023strategy2060": (["President of the Republic of Kazakhstan"], "2023"),
    "kazakhstan2024green": (["President of the Republic of Kazakhstan"], "2024"),
    "kazakhstan2026nuclear": (["President of the Republic of Kazakhstan"], "2026"),
    "iea2012hele": (["IEA"], "2012"),
    "iea2018cement": (["IEA and Cement Sustainability Initiative"], "2018"),
    "iea2020steel": (["IEA"], "2020"),
    "iea2021ammonia": (["IEA"], "2021"),
    "iea2022kazakhstan": (["IEA"], "2022a"),
    "iea2022heatpumps": (["IEA"], "2022b"),
    "iea2023nze": (["IEA"], "2023"),
    "iea2026methane": (["IEA"], "2026a"),
    "iea2026evoutlook": (["IEA"], "2026b"),
    "bashmakov2022industry": (["Bashmakov et al."], "2022"),
    "eula2023pathway": (["European Lime Association"], "2023"),
    "jrc2007lvicaaf": (["European Commission"], "2007"),
    "menzies2024whitepaper": (["Menzies et al."], "2024"),
    "holtz2025dekame": (["Holtz et al."], "2025"),
    "jayakumari2026agglomerates": (["Jayakumari et al."], "2026"),
    "ipcc2006guidelines": (["IPCC"], "2006"),
    "ipcc2019refinement": (["IPCC"], "2019"),
    "kazakhstan2023crf": (["Republic of Kazakhstan"], "2023"),
    "kazakhstan2025crt": (["Republic of Kazakhstan"], "2025a"),
    "kazakhstan2025fmcp": (["Republic of Kazakhstan"], "2025b"),
    "kazakhstan2025nid": (["Republic of Kazakhstan"], "2025c"),
    "kazakhstan2025btr1": (["Republic of Kazakhstan"], "2025d"),
    "kazakhstan2026crt": (["Republic of Kazakhstan"], "2026a"),
    "kazakhstan2026nid": (["Republic of Kazakhstan"], "2026b"),
    "kazakhstan2026btr2": (["Republic of Kazakhstan"], "2026c"),
    "bns2025industrial": (["BNS", "Bureau of National Statistics"], "2022–2026"),
    "bns2025balance": (["Bureau of National Statistics"], "2025"),
    "mne2024forecast": (["Ministry of National Economy", "Ministry of National Economy of the Republic of Kazakhstan"], "2024"),
    "mne2025longterm": (["Ministry of National Economy"], "2025"),
    "moe2026balance": (["Ministry of Energy"], "2026a"),
    "moe2026report": (["Ministry of Energy"], "2026b"),
    "unlu2024messageix": (["Ünlü et al."], "2024"),
    "agora2025kazakhstan": (["Agora Energiewende"], "2025"),
    "cat2024kazakhstan": (["Climate Action Tracker"], "2024"),
    "worldbank2022ccdr": (["World Bank Group"], "2022"),
    "kegoc2025annual": (["KEGOC"], "2025"),
    "un2024wpp": (["United Nations"], "2024"),
    "ember2026yearly": (["Ember"], "2026"),
    "owid2026co2": (["Our World in Data"], "2026a"),
    "owid2026energy": (["Our World in Data"], "2026b"),
    "poland2026necp": (["Ministerstwo Energii"], "2026"),
    "southafrica2021ndc": (["Republic of South Africa"], "2021"),
    "southafrica2025ndc": (["Republic of South Africa"], "2025"),
    "southafrica2022jetip": (["The Presidency"], "2022"),
    "southafrica2025irp": (["Department of Electricity and Energy"], "2025"),
    "southafrica2026btr2": (["Department of Forestry, Fisheries and the Environment"], "2026"),
    "russia2020decree666": (["President of the Russian Federation"], "2020"),
    "russia2025decree547": (["President of the Russian Federation"], "2025"),
    "russia2021strategy": (["Government of the Russian Federation"], "2021"),
    "russia2024scheme": (["Government of the Russian Federation"], "2024"),
    "russia2026crt": (["Russian Federation"], "2026a"),
    "russia2026nid": (["Russian Federation"], "2026b"),
    "azerbaijan2025decision335": (["Cabinet of Ministers of the Republic of Azerbaijan"], "2025"),
    "azerbaijan2026ghg": (["State Statistical Committee of the Republic of Azerbaijan"], "2026"),
    "azerbaijan2022strategy": (["Republic of Azerbaijan"], "2022"),
    "uzbekistan2021ndc": (["Republic of Uzbekistan"], "2021"),
    "uzbekistan2020concept": (["Ministry of Energy of the Republic of Uzbekistan"], "2020"),
    "uzbekistan2019pp4477": (["President of the Republic of Uzbekistan"], "2019"),
    "uzbekistan2022pp436": (["President of the Republic of Uzbekistan"], "2022"),
    "kyrgyzstan2025ndc": (["Kyrgyz Republic"], "2025"),
    "madeddu2020electrification": (["Madeddu et al."], "2020"),
    "fransen2023implementation": (["Fransen et al."], "2023"),
    "nascimento2022twenty": (["Nascimento et al."], "2022"),
    "laegreid2023coal": (["Lægreid et al."], "2023"),
    "muttitt2023coal": (["Muttitt et al."], "2023"),
}
YEAR = r"(?<![\w–.])(?:19|20)\d\d(?:–(?:19|20)\d\d)?[a-d]?(?![\w%])"


def citations(text: str) -> tuple[set[str], list[str]]:
    """Return the cited bib keys and the citations that match no entry."""
    names = {n: {y: k for k, (nn, y) in CITE.items() if n in nn} for k0 in CITE for n in CITE[k0][0]}
    # A longer name wins, so "Republic of Kazakhstan" is not found inside "Government of the Republic ...".
    pattern = "|".join(re.escape(n) for n in sorted(names, key=len, reverse=True))
    found, unknown = set(), []
    for m in re.finditer(rf"(?<!\w)({pattern})(?: \(([^)]*)\)|, ([^;)|]*))", text):
        name, inside, after = m[1], m[2], m[3]
        if inside is not None:
            years = re.findall(YEAR, inside)
            if not re.match(YEAR, inside):
                continue
        else:
            if not re.match(YEAR, after):
                continue
            # "A, 2023, 2025a, 2026a": years up to the first piece that is not a year.
            years = []
            for piece in after.split(","):
                if re.fullmatch(YEAR, piece.strip()):
                    years.append(piece.strip())
                else:
                    break
            if not years:
                years = [re.match(YEAR, after)[0]]
        for y in years:
            if y in names[name]:
                found.add(names[name][y])
            else:
                unknown.append(f"{name} {y}")
    # Any other "Name (2024" or "Name, 2024)" is a citation that the table above does not know.
    for m in re.finditer(r"([A-ZÜ][\w.’'-]+(?: et al\.)?)(?: \((20\d\d[a-d]?)[,);]|, (20\d\d[a-d]?)(?:\)|, (?:с|pp?|табл|Table|рис|Fig)\b))", text):
        if not any(n.endswith(m[1]) for n in names) and not re.match(r"(CRT|CRF|NID|LEAP|CO2)", m[1]):
            unknown.append(m[0])
    return found, unknown


# --- reference list -------------------------------------------------------
def read_bib() -> dict[str, dict[str, str]]:
    out = {}
    for kind, key, body in re.findall(r"@(\w+)\{([^,]+),(.*?)\n\}", BIB.read_text(encoding="utf-8"), re.S):
        fields = {a.lower(): v for a, v in re.findall(r"(\w+)\s*=\s*\{(.*?)\}\s*,?\s*(?=\n|$)", body, re.S)}
        out[key] = {"kind": kind, **fields}
    return out


def clean(s: str) -> str:
    s = s.replace('{\\"U}', "Ü").replace('{\\"u}', "ü").replace("{\\ae}", "æ").replace('{\\"o}', "ö")
    s = s.replace("\\&", "&").replace("\\_", "_").replace("---", "—").replace("--", "–")
    s = s.replace("``", "“").replace("''", "”")
    return re.sub(r"\s+", " ", re.sub(r"[{}]", "", s)).strip()


def person(name: str) -> str:
    if "," not in name:
        return name
    last, first = [x.strip() for x in name.split(",", 1)]
    parts = [p for p in re.split(r"\s+", first) if p]
    return last + ", " + " ".join("-".join(q[0] + "." for q in p.split("-") if q) for p in parts)


def people(raw: str) -> str:
    whole = re.fullmatch(r"\{(.*)\}", raw)
    if whole and " and {" not in raw and "}" not in whole[1]:
        return clean(raw)
    names = [person(clean(n)) for n in re.split(r"\s+and\s+(?![^{]*\})", raw)]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + ", & " + names[-1]


def reference(key: str, e: dict[str, str]) -> str:
    g = lambda f: clean(e.get(f, ""))
    author, title = people(e["author"]), g("title")
    head = f"{author}{'' if author.endswith('.') else '.'} ({CITE[key][1]}). "
    dot = "" if title.endswith((".", "?", "!")) else "."
    if e["kind"] == "article":
        vol = f", {g('volume')}" if g("volume") else ""
        num = f"({g('number')})" if g("number") else ""
        if num and not vol:
            num = ", " + num
        body = f"{title}{dot} *{g('journal')}*{vol}{num}" + (f", {g('pages')}" if g("pages") else "") + "."
    elif e["kind"] in ("incollection", "inproceedings"):
        ed = people(e["editor"]) + (" (Eds.), " if " and " in e["editor"] else " (Ed.), ") if e.get("editor") else ""
        body = f"{title}{dot} In {ed}*{g('booktitle')}*" + (f" (pp. {g('pages')})" if g("pages") else "") + "."
        body += f" {g('publisher')}." if g("publisher") else ""
    else:
        body = f"*{title}*{dot}"
        for f in ("howpublished", "institution", "publisher"):
            if g(f) and g(f) != author:
                body += f" {g(f)}" + ("" if g(f).endswith(".") else ".")
    link = f" https://doi.org/{g('doi')}" if g("doi") else (f" {g('url')}" if g("url") else "")
    return head + body + link


def reference_list(keys: set[str], lang: str) -> str:
    bib = read_bib()
    rows = sorted(keys, key=lambda k: (people(bib[k]["author"]).replace("Ü", "U").replace("æ", "ae").lower(), CITE[k][1]))
    note = ("Буквы при годах общие для статьи и приложения." if lang == "ru"
            else "The letters after the years are shared by the article and the supplement.")
    title = "Список литературы" if lang == "ru" else "References"
    return f"## {title}\n\n{note}\n\n" + "\n\n".join(reference(k, bib[k]) for k in rows) + "\n"


# --- assembly -------------------------------------------------------------
def load(stem: str, lang: str) -> str:
    return (SRC / f"{stem}{'_en' if lang == 'en' else ''}.md").read_text(encoding="utf-8")


def front(lang: str) -> dict[str, str]:
    parts = re.split(r"^## (title|authors|abstract|statements)\n", load("00_front_matter", lang), flags=re.M)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


def section(number: str, stem: str, lang: str) -> str:
    m = re.search(rf"^## {re.escape(number)}\. .*?(?=^## |\Z)", load(stem, lang), re.M | re.S)
    if not m:
        raise SystemExit(f"Section {number} not found in {stem} ({lang})")
    return m[0].strip()


def tidy(text: str) -> str:
    text = text.replace("](../../figures/", "](../figures/")
    left = re.findall(r"\]\((?!\.\./figures/|https?://)[^)]*\)", text)
    if left:
        raise SystemExit(f"Internal links left in the assembled text: {left}")
    return re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"


def cited(text: str, what: str) -> set[str]:
    keys, unknown = citations(text)
    if unknown:
        raise SystemExit(f"{what}: citations without an entry: {sorted(set(unknown))}")
    return keys


def article(lang: str) -> str:
    f = front(lang)
    out = [f"# {f['title']}", f["authors"], f["abstract"]]
    chapter = ""
    for number, stem in ORDER:
        if number[0] != chapter:
            chapter = number[0]
            out.append(f"## {chapter}. {CHAPTERS[lang][chapter]}")
        out.append("#" + section(number, stem, lang))
    tail = load("08_discussion_conclusion", lang)
    out.append(tail[re.search(r"^## 4\. ", tail, re.M).start():].strip())
    text = "\n\n".join(out)
    return tidy("\n\n".join([text, f["statements"], reference_list(cited(text, f"article {lang}"), lang)]))


def supplement(lang: str) -> str:
    f, body = front(lang), load("supplement", lang)
    m = re.search(r"^> .*\n", body, re.M)
    head = "Приложение" if lang == "ru" else "Supplement"
    kind = "Приложение к статье" if lang == "ru" else "Supplement to the article"
    quote = f"«{f['title']}»" if lang == "ru" else f"“{f['title']}”"
    text = f"# {head}\n\n{kind} {quote}\n\n" + body[m.end():].strip()
    return tidy(text + "\n\n" + reference_list(cited(text, f"supplement {lang}"), lang))


def targets() -> dict[Path, str]:
    docs = ROOT / "docs"
    return {docs / f"article_full_{s}{lang}.md": (supplement(lang) if s else article(lang))
            for lang in ("ru", "en") for s in ("", "supplement_")}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--docx", action="store_true", help="also write the Word drafts")
    args = ap.parse_args()
    for path, text in targets().items():
        path.write_text(text, encoding="utf-8")
        print(f"{path.relative_to(ROOT)}: {len(text.split()):,} words with tables and references")
    if args.docx:
        from build_article_docx import build  # local module, needs python-docx
        build()


if __name__ == "__main__":
    main()
