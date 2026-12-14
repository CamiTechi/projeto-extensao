"""Ícones SVG embutidos (traço simples, herdam a cor do texto via currentColor).

Uso nos templates:  {% load icones %}  ...  {% icone "pin" %}  ou  {% icone "star" "minha-classe" preenchido=True %}
"""
from django import template
from django.utils.html import format_html
from django.utils.safestring import mark_safe

register = template.Library()

_ICONES = {
    "search": '<circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.2" y2="16.2"/>',
    "pin": '<path d="M12 21c-4-4.5-7-8-7-11a7 7 0 0 1 14 0c0 3-3 6.5-7 11z"/><circle cx="12" cy="10" r="2.3"/>',
    "list": '<line x1="4" y1="6" x2="20" y2="6"/><line x1="4" y1="12" x2="20" y2="12"/><line x1="4" y1="18" x2="20" y2="18"/>',
    "check": '<polyline points="4,13 9,18 20,6"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><line x1="3" y1="12" x2="21" y2="12"/><path d="M12 3c3 2.5 3 15.5 0 18"/><path d="M12 3c-3 2.5-3 15.5 0 18"/>',
    "leaf": '<path d="M5 20c0-8 5-14 14-15-1 8-6 13-14 15z"/><path d="M6 19c3-3 6-6 9-10"/>',
    "recycle": '<path d="M20 11a8 8 0 0 0-14.5-4.5"/><polyline points="5.5 2.5 5.5 6.5 9.5 6.5"/><path d="M4 13a8 8 0 0 0 14.5 4.5"/><polyline points="18.5 21.5 18.5 17.5 14.5 17.5"/>',
    "droplet": '<path d="M12 3s6 7 6 11a6 6 0 0 1-12 0c0-4 6-11 6-11z"/>',
    "wind": '<path d="M3 8h10a3 3 0 1 0-3-3"/><path d="M3 13h14a3 3 0 1 1-3 3"/><path d="M3 18h8"/>',
    "paw": '<circle cx="7" cy="7" r="1.6"/><circle cx="12" cy="5" r="1.6"/><circle cx="17" cy="7" r="1.6"/><path d="M7 12a5 5 0 0 0 10 0c0-3-2-4-5-4s-5 1-5 4z"/>',
    "cross": '<circle cx="12" cy="12" r="9"/><line x1="12" y1="8" x2="12" y2="16"/><line x1="8" y1="12" x2="16" y2="12"/>',
    "bulb": '<path d="M9 18h6"/><path d="M10 21h4"/><path d="M12 3a6 6 0 0 0-4 10.5c.6.6 1 1.5 1 2.5h6c0-1 .4-1.9 1-2.5A6 6 0 0 0 12 3z"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5" fill="currentColor" stroke="none"/>',
    "heart": '<path d="M12 20s-7-4.3-9.5-8.5C.7 7.8 3 4 7 4c2 0 3.6 1.1 5 3 1.4-1.9 3-3 5-3 4 0 6.3 3.8 4.5 7.5C19 15.7 12 20 12 20z"/>',
    "users": '<circle cx="9" cy="8" r="3"/><path d="M3 20c0-4 3-6 6-6s6 2 6 6"/><circle cx="17" cy="9" r="2.3"/><path d="M15 20c0-3 1.5-5 4-5.5"/>',
    "book": '<path d="M12 6c-2-1.5-5-2-8-1v13c3-1 6-.5 8 1 2-1.5 5-2 8-1V5c-3-1-6-.5-8 1z"/>',
    "chat": '<path d="M21 11.5a8.4 8.4 0 0 1-8.9 8.4 8.9 8.9 0 0 1-3.9-.9L3 21l1.9-5.5A8.4 8.4 0 1 1 21 11.5z"/>',
    "star": '<polygon points="12,3 14.7,9.3 21.5,9.9 16.3,14.3 17.9,21 12,17.3 6.1,21 7.7,14.3 2.5,9.9 9.3,9.3"/>',
    "info": '<circle cx="12" cy="12" r="9"/><line x1="12" y1="11" x2="12" y2="16"/><circle cx="12" cy="7.5" r="0.9" fill="currentColor" stroke="none"/>',
    "alert": '<path d="M12 3 2 20h20L12 3z"/><line x1="12" y1="9" x2="12" y2="14"/><circle cx="12" cy="17" r="0.9" fill="currentColor" stroke="none"/>',
    "scissors": '<circle cx="6" cy="6" r="2.2"/><circle cx="6" cy="18" r="2.2"/><line x1="20" y1="4" x2="8" y2="16"/><line x1="8" y1="8" x2="20" y2="20"/>',
    "sparkle": '<circle cx="12" cy="14" r="5"/><line x1="12" y1="3" x2="12" y2="6"/><line x1="6" y1="6" x2="8" y2="8"/><line x1="18" y1="6" x2="16" y2="8"/>',
    "package": '<rect x="3" y="8" width="18" height="12" rx="1"/><path d="M3 8l9-5 9 5"/><line x1="12" y1="8" x2="12" y2="20"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="1"/><path d="M3 6l9 7 9-7"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 20c0-4.5 3.5-7 8-7s8 2.5 8 7"/>',
    "trending": '<polyline points="3,17 9,11 13,15 21,6"/><polyline points="15,6 21,6 21,12"/>',
    "edit": '<path d="M4 20h4l10-10-4-4L4 16v4z"/><path d="M13 7l4 4"/>',
}


@register.simple_tag
def icone(nome, classe="", preenchido=False):
    """SVG inline decorativo (aria-hidden). ``preenchido`` pinta o desenho (ex.: estrela cheia)."""
    interno = _ICONES.get(nome)
    if interno is None:
        raise ValueError(f"Ícone desconhecido: {nome!r}")
    classes = f"icone {classe}".strip()
    return format_html(
        '<svg class="{}" viewBox="0 0 24 24" fill="{}" stroke="currentColor" stroke-width="2" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{}</svg>',
        classes,
        "currentColor" if preenchido else "none",
        mark_safe(interno),
    )
