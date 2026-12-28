from math import ceil

import markdown
import nh3
from django.utils.safestring import mark_safe
from markdown.extensions.toc import slugify_unicode


def render_note(body):
    md = markdown.Markdown(
        extensions=["toc", "fenced_code", "tables", "codehilite", "sane_lists"],
        extension_configs={
            "toc": {
                "slugify": lambda name, sep: "section-" + slugify_unicode(name, sep),
                "toc_depth": "2-3",
            },
            "codehilite": {"guess_lang": False},
        },
    )
    html = nh3.clean(
        md.convert(body),
        tags=set("a p strong em blockquote ul li ol table thead tbody th td tr hr br "
                 "img h1 h2 h3 h4 h5 h6 pre code div span del sup sub".split()),
        attributes={
            "a": {"href", "title"}, "img": {"src", "title", "alt"},
            **{f"h{level}": {"id"} for level in range(1, 7)},
            "div": {"class"}, "span": {"class"}, "code": {"class"},
        },
        url_schemes={"https", "http", "mailto"},
    )
    return {
        "html": mark_safe(html),
        "toc": md.toc_tokens,
        "minutes": max(1, ceil(len(body) / 350)),
    }
