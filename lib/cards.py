"""The "Greetings from" postcard, shared by the trip and compare pages."""

from lib.factors import BY_KEY, KEYS, fmt
from lib.theme import INK, MUTED, ORANGE


def postcard_html(row, weights: dict, n_ranked: int, accent: str | None = None,
                  wins: set | None = None, tag: str | None = None) -> str:
    """HTML for one county's postcard.

    accent: border and shadow color (to tie the card to a chart color).
    wins:   factor keys on which this county beats the other one (marked with a check).
    tag:    a small label above "Greetings from", such as "Stop A".
    """
    wins = wins or set()
    lines = []
    for k in KEYS:
        f = BY_KEY[k]
        score = f" · score {row[f'score_{k}']:.0f}/100" if weights[k] > 0 else " · not weighted"
        mark = ' <b style="color:#2A7F7A;">✓ better</b>' if k in wins else ""
        lines.append(f"<div><b>{f['label']}</b>: {fmt(k, row[f['column']])}"
                     f'<span style="color:{MUTED};">{score}</span>{mark}</div>')
    people = "" if row.POPESTIMATE2024 != row.POPESTIMATE2024 else f"{row.POPESTIMATE2024:,.0f} residents · "
    metro = row["CBSA Title"] if isinstance(row["CBSA Title"], str) else "outside any metro area"
    style = f"max-width:560px;{f'border-color:{accent};box-shadow:6px 6px 0 {accent};' if accent else ''}"
    tag_html = (f'<div style="font-family:Alfa Slab One;color:{accent or ORANGE};font-size:0.95rem;">{tag}</div>'
                if tag else "")
    return (
        f'<div class="postcard" style="{style}">'
        f'<div class="stamp">#{int(row["rank"])}<br><small>of {n_ranked:,}</small></div>'
        f'{tag_html}'
        f'<div style="font-size:0.75rem;letter-spacing:0.12em;white-space:nowrap;">GREETINGS FROM</div>'
        f'<h3>{row.place}</h3>'
        f'<div style="font-size:2rem;font-family:Alfa Slab One;color:{ORANGE};">{row.fit_score:.1f}'
        f'<span style="font-size:0.9rem;color:{INK};"> fit score / 100</span></div>'
        f'<div style="margin:0.3rem 0 0.6rem 0;color:{MUTED};">{people}{metro}</div>'
        + "".join(lines) + "</div>"
    )
