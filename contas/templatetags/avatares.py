"""{% avatar usuario "classe-extra" %}: foto do perfil ou, sem foto, as iniciais do nome."""
from django import template
from django.utils.html import format_html

from contas.models import Perfil

register = template.Library()


def _iniciais(usuario):
    nome = (usuario.first_name or usuario.username or "?").split()
    if len(nome) >= 2:
        return (nome[0][0] + nome[-1][0]).upper()
    return nome[0][:2].upper()


@register.simple_tag
def avatar(usuario, classe=""):
    perfil = Perfil.objects.filter(user=usuario).only("foto").first()
    if perfil and perfil.foto:
        return format_html(
            '<img class="avatar-img {}" src="{}" alt="Foto de {}">',
            classe,
            perfil.foto.url,
            usuario.first_name or "perfil",
        )
    return format_html(
        '<span class="avatar-iniciais {}" aria-hidden="true">{}</span>', classe, _iniciais(usuario)
    )
