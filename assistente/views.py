from django.shortcuts import redirect, render

from .forms import MensagemForm
from .models import Mensagem
from .services import responder


def _chave_sessao(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


def chat(request):
    chave = _chave_sessao(request)
    if request.method == "POST":
        form = MensagemForm(request.POST)
        if form.is_valid():
            texto = form.cleaned_data["texto"]
            Mensagem.objects.create(session_key=chave, autor=Mensagem.AUTOR_USUARIO, texto=texto)
            Mensagem.objects.create(
                session_key=chave, autor=Mensagem.AUTOR_ASSISTENTE, texto=responder(texto)
            )
            return redirect("assistente:chat")
    else:
        form = MensagemForm()
    mensagens = Mensagem.objects.filter(session_key=chave)
    return render(request, "assistente/chat.html", {"form": form, "mensagens": mensagens})
