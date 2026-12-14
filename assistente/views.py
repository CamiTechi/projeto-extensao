<<<<<<< HEAD
from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import ia
from .forms import CorrecaoForm, FotoForm, MensagemForm
from .identificacao import IAIndisponivel, ImagemInvalida, identificar_por_imagem
from .models import Mensagem
from .services import responder, texto_da_orientacao, texto_da_sugestao

MAX_FOTOS_POR_SESSAO = 10


def _limite_ia_por_hora():
    return getattr(settings, "IA_MAX_MENSAGENS_POR_HORA", 30)
=======
from django.shortcuts import redirect, render

from .forms import MensagemForm
from .models import Mensagem
from .services import responder
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b


def _chave_sessao(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


<<<<<<< HEAD
def _assistente(chave, texto, **extras):
    return Mensagem.objects.create(session_key=chave, autor=Mensagem.AUTOR_ASSISTENTE, texto=texto, **extras)


def _usuario(chave, texto, **extras):
    return Mensagem.objects.create(session_key=chave, autor=Mensagem.AUTOR_USUARIO, texto=texto, **extras)


=======
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
def chat(request):
    chave = _chave_sessao(request)
    if request.method == "POST":
        form = MensagemForm(request.POST)
        if form.is_valid():
            texto = form.cleaned_data["texto"]
<<<<<<< HEAD
            historico = list(
                Mensagem.objects.filter(session_key=chave).values_list("autor", "texto")
            )[-ia.MAX_MENSAGENS_HISTORICO:]
            # limite por visitante para controlar o custo da IA; passado dele, só as regras respondem
            recentes = Mensagem.objects.filter(
                session_key=chave, autor=Mensagem.AUTOR_USUARIO,
                criada_em__gte=timezone.now() - timedelta(hours=1),
            ).count()
            _usuario(chave, texto)
            resposta = responder(texto, historico, usar_ia=recentes < _limite_ia_por_hora())
            if resposta.tipo == "sugestao":
                ident = resposta.identificacao
                _assistente(
                    chave, resposta.texto, tipo=Mensagem.TIPO_SUGESTAO,
                    categoria=ident.categoria, material=ident.material,
                    status=Mensagem.STATUS_PENDENTE, origem=Mensagem.ORIGEM_TEXTO,
                )
            else:
                _assistente(chave, resposta.texto, tipo=resposta.tipo, categoria=resposta.categoria)
            return redirect("assistente:chat")
    else:
        form = MensagemForm()
    contexto = {
        "form": form,
        "foto_form": FotoForm(),
        "correcao_form": CorrecaoForm(),
        "mensagens": Mensagem.objects.filter(session_key=chave).select_related("categoria", "material"),
        "ia_ativa": ia.disponivel(),
    }
    return render(request, "assistente/chat.html", contexto)


@require_POST
def enviar_foto(request):
    """Identifica o material por foto (IA) e propõe a categoria para o usuário confirmar."""
    chave = _chave_sessao(request)
    form = FotoForm(request.POST, request.FILES)
    if not form.is_valid():
        messages.error(request, form.errors["foto"][0])
        return redirect("assistente:chat")

    enviadas = Mensagem.objects.filter(
        session_key=chave, origem=Mensagem.ORIGEM_FOTO, autor=Mensagem.AUTOR_USUARIO
    ).count()
    if enviadas >= MAX_FOTOS_POR_SESSAO:
        messages.error(request, "Você atingiu o limite de fotos desta conversa. Descreva o material em texto.")
        return redirect("assistente:chat")

    arquivo = form.cleaned_data["foto"]
    _usuario(chave, "Enviei uma foto para identificar.", origem=Mensagem.ORIGEM_FOTO)
    try:
        ident = identificar_por_imagem(arquivo.read())
    except ImagemInvalida as erro:
        _assistente(chave, str(erro), tipo=Mensagem.TIPO_AJUDA)
    except IAIndisponivel:
        _assistente(
            chave,
            "A identificação por foto não está disponível agora. Descreva o material em texto "
            "(por exemplo: pilha, lâmpada, garrafa PET) que eu te ajudo.",
            tipo=Mensagem.TIPO_AJUDA,
        )
    else:
        if ident is None:
            _assistente(
                chave,
                "Não consegui reconhecer um resíduo dessas categorias na foto. Tente outra foto, "
                "mais de perto e com boa luz, ou descreva o material em texto.",
                tipo=Mensagem.TIPO_AJUDA,
            )
        else:
            _assistente(
                chave, texto_da_sugestao(ident, "foto"), tipo=Mensagem.TIPO_SUGESTAO,
                categoria=ident.categoria, material=ident.material, confianca=ident.confianca,
                status=Mensagem.STATUS_PENDENTE, origem=Mensagem.ORIGEM_FOTO,
            )
    return redirect("assistente:chat")


def _sugestao_pendente(request, mensagem_id):
    chave = _chave_sessao(request)
    return chave, get_object_or_404(
        Mensagem, pk=mensagem_id, session_key=chave,
        tipo=Mensagem.TIPO_SUGESTAO, status=Mensagem.STATUS_PENDENTE,
    )


@require_POST
def confirmar(request, mensagem_id):
    """Usuário confirmou a sugestão: mostra orientação de descarte e cuidados (US20)."""
    chave, sugestao = _sugestao_pendente(request, mensagem_id)
    sugestao.status = Mensagem.STATUS_CONFIRMADA
    sugestao.save(update_fields=["status"])
    _usuario(chave, "Sim, está correto.")
    _assistente(
        chave, texto_da_orientacao(sugestao.categoria, sugestao.material),
        categoria=sugestao.categoria, material=sugestao.material,
    )
    return redirect("assistente:chat")


@require_POST
def corrigir(request, mensagem_id):
    """Usuário corrigiu a categoria: a orientação passa a ser a da categoria escolhida."""
    chave, sugestao = _sugestao_pendente(request, mensagem_id)
    form = CorrecaoForm(request.POST)
    if not form.is_valid():
        messages.error(request, form.errors["categoria"][0])
        return redirect("assistente:chat")
    categoria = form.cleaned_data["categoria"]
    sugestao.status = Mensagem.STATUS_CORRIGIDA
    sugestao.save(update_fields=["status"])
    _usuario(chave, f"Na verdade é: {categoria.nome}.")
    _assistente(chave, texto_da_orientacao(categoria, corrigida=True), categoria=categoria)
    return redirect("assistente:chat")
=======
            Mensagem.objects.create(session_key=chave, autor=Mensagem.AUTOR_USUARIO, texto=texto)
            Mensagem.objects.create(
                session_key=chave, autor=Mensagem.AUTOR_ASSISTENTE, texto=responder(texto)
            )
            return redirect("assistente:chat")
    else:
        form = MensagemForm()
    mensagens = Mensagem.objects.filter(session_key=chave)
    return render(request, "assistente/chat.html", {"form": form, "mensagens": mensagens})
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
