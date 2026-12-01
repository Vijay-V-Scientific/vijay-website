"""Cut the saved one-pager into its top-level <section> blocks, verbatim."""
import re


def parse_sections(html):
    """Return {tag: full_html} for every top-level <section>, in document order.

    Tags are the section's id, or a positional name (trust / cta) for the two
    id-less bands. Sections are flat (max nesting depth 1, verified), so a
    section runs from its <section ...> to the next <section> or the footer.
    """
    opens = [(m.start(), m.group(0)) for m in re.finditer(r"<section\b[^>]*>", html)]
    stop = html.find("<footer")
    out = {}
    pos_counter = 0
    for i, (start, tag) in enumerate(opens):
        gid = re.search(r'id="([^"]+)"', tag)
        if gid:
            key = gid.group(1)
        elif "cta-band" in tag:
            key = "cta-band"
        elif "trust" in tag:
            key = "trust"
        else:
            pos_counter += 1
            key = f"section-{pos_counter}"
        nxt = opens[i + 1][0] if i + 1 < len(opens) else stop
        end = html.rfind("</section>", start, nxt if nxt > start else stop)
        if end == -1:
            end = html.find("</section>", start)
        out[key] = html[start:end + len("</section>")].strip()
    return out
