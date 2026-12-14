<<<<<<< HEAD
# DescarteAqui — Sprint 1 + Sprint 2 (Django)

Plataforma de descarte de resíduos — Projeto de Extensão I.
=======
# EcoDescarte (DescarteAqui) — Sprint 1 (Django)

Plataforma de descarte de resíduos — Projeto de Extensão I.
Implementação segue o design definido no Balsamiq do time.
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b

## Como rodar

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate           # cria o banco e carrega as 8 categorias / 39 materiais
<<<<<<< HEAD
python manage.py createsuperuser   # acesso ao /admin/ (cadastro de pontos de coleta)
python manage.py carregar_pontos_cuiaba    # 21 pontos REAIS de Cuiabá (precisa de internet)
python manage.py runserver
```

Testes: `python manage.py test` (a suíte inclui as contas, os favoritos e o comando dos pontos de Cuiabá; a API do Gemini, o BrasilAPI e o Nominatim são simulados, então rodam sem internet).

## Variáveis de ambiente (todas opcionais)

| Variável | Para quê |
|---|---|
| `GEMINI_API_KEY` | Liga o **assistente com IA** (chat e foto). Chave gratuita em https://aistudio.google.com/apikey. Sem ela o chat funciona só por regras (FAQ + palavras-chave) e a identificação por foto avisa que está indisponível. |
| `GEMINI_MODEL` | Modelo usado (padrão `gemini-4-hydrogen`, que tem plano gratuito). Os nomes mudam com frequência: se aparecer erro 404, confira a lista atual em https://ai.google.dev/gemini-api/docs/models. |
| `GEMINI_THINKING_LEVEL` | Quanto o modelo "pensa" antes de responder (padrão `low`, mais rápido e gasta menos da cota). Defina como vazio se o modelo escolhido não aceitar o parâmetro. |
| `IA_MAX_MENSAGENS_POR_HORA` | Limite de mensagens por visitante por hora que usam a IA (padrão 30), para proteger a cota gratuita. |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | SMTP real para a recuperação de senha. Sem `EMAIL_HOST`, o e-mail aparece no terminal. |
| `NOMINATIM_USER_AGENT` | Identificação enviada ao Nominatim (exigência da política de uso). |

Centro e zoom iniciais do mapa: `MAPA_CENTRO` e `MAPA_ZOOM` em `config/settings.py` (padrão: Cuiabá-MT).

## Histórias da Sprint 2

| História | Onde está |
|---|---|
| US02 Contato | `/contato/` |
| US05 / US06 Espaço informativo e orientações | `informativo` (`/como-descartar/`, `/cuidados-no-descarte/`, ...); textos em `residuos/orientacoes.py` |
| US10 Pontos que aceitam o material | `/busca/api/pontos/` + `/busca/mapa/` |
| US11 Distância | Haversine em `busca/geocodificacao.py`; CEP → coordenadas via BrasilAPI (plano B: Nominatim) |
| US12 Ordenar | Por proximidade (padrão) ou por nome, escolha do usuário |
| US13 Lista e mapa | Leaflet + OpenStreetMap (Leaflet vem junto, em `static/vendor/leaflet`) |
| US14 Informações do ponto | `/busca/pontos/<id>/` (endereço, horário, contato, materiais, atualização) |
| US17 Responder dúvidas | IA com base de conhecimento do site; plano B: 14 perguntas frequentes em `assistente/faq.py` |
| US18 Identificar por texto | IA ou palavras-chave; o usuário **confirma ou corrige** a categoria |
| US19 Identificar por foto | `/assistente/foto/` (IA de visão, com nível de confiança; a foto não é salva) |
| US20 Orientações no chat | Depois de confirmar/corrigir: como descartar + cuidados da categoria |
| US24 Editar dados e recuperar senha | `/contas/perfil/editar/`, `/contas/perfil/senha/`, `/contas/recuperar-senha/` |
| US25 Avaliar e comentar | Formulário em cada ponto; "Minhas avaliações" lista as suas |
| US28 / US29 / US30 Gerenciar pontos | Django admin (`/admin/` → Pontos de coleta): cadastrar, editar (registra a data), remover (com confirmação) e ativar/desativar em lote |

### Contas (completas)

| Recurso | Onde está |
|---|---|
| Cadastro, login (e-mail + senha), logout | `/contas/cadastro/`, `/contas/entrar/`, menu do avatar |
| Foto de perfil, bairro e "sobre você" | `/contas/perfil/editar/` (a foto é recortada em quadrado 256×256 e regravada em JPEG; sem foto, aparecem as iniciais) |
| Perfil público | `/contas/usuarios/<id>/`: nome, foto, bairro, bio e avaliações. **Começa privado**; a pessoa escolhe tornar público. E-mail e telefone nunca aparecem |
| Locais favoritos | Botão "Favoritar" na página do ponto e na lista do mapa; lista em `/contas/perfil/favoritos/` (ordem: recentes, nome ou melhor avaliados) |
| Avaliações da comunidade (US26) | Na página de cada ponto, com média e link para o perfil de quem é público (quem é privado aparece como "Anônimo") |
| Excluir conta | `/contas/perfil/excluir/` (pede a senha; apaga avaliações, favoritos e foto) |

As fotos ficam na pasta `media/` (ignorada pelo git). O `pip install -r requirements.txt` agora instala também o Pillow, necessário para as fotos.

Ficam para a Sprint 3: reportar informações incorretas (US27) e gerenciar conteúdo e moderação (US31-US33).

## Como o assistente funciona

1. A mensagem vai para a IA junto com as últimas 10 mensagens da conversa e um prompt com as categorias, as orientações e as perguntas frequentes do site.
2. A IA só devolve *dados* (texto + categoria/material). O servidor confere a categoria e o material no banco, descarta o que não existir e monta sozinho os botões e links.
3. Se o usuário descreveu um material, aparece "Está correto?" com **Confirmar / Corrigir**; só então o site mostra a orientação oficial de descarte e cuidados.
4. Sem chave, com a IA fora do ar ou acima do limite por hora, as regras (FAQ + palavras-chave) respondem.

Privacidade e segurança: o texto e a foto enviados ao chat são processados pela API do Google Gemini; a foto não é guardada pelo site. No plano gratuito, o Google pode usar o conteúdo enviado para melhorar seus produtos, então não envie dados pessoais nem fotos com pessoas ou documentos. A resposta da IA é exibida como texto puro (sem HTML), a chave fica só no servidor, e o prompt manda recusar pedidos fora do tema, inventar endereços de pontos ou dar orientação médica. Ainda assim, uma IA pode errar: o chat avisa isso para o usuário.

## Pontos de coleta reais de Cuiabá

`python manage.py carregar_pontos_cuiaba` cadastra 21 pontos reais de Cuiabá e Várzea Grande (shoppings Pantanal, Popular e Estação Cuiabá, Ecoponto do Sistema Fiemt, Assaí, Multicasa, Mix Útil, Eletrônica Franlin, Phloraceae e seis unidades da Drogasil). Os endereços e os materiais vêm de fontes públicas (Green Eletron, eCycle, sites dos shoppings e da Fiemt).

As **coordenadas não estão fixas no código**: o comando as busca no OpenStreetMap (Nominatim) a partir do endereço e imprime o que achou. Um ponto que não for localizado é pulado, em vez de cair no lugar errado. Use `--simular` para só ver as coordenadas e `--remover` para apagar os pontos desta lista. Depois de rodar, **confira cada marcador em `/busca/mapa/`**: para avenidas longas sem o número no OpenStreetMap, o marcador pode ficar alguns quarteirões deslocado; corrija em `/admin/`.

Horários mudam e alguns pontos são programas temporários (o Ecoponto da Fiemt foi divulgado em 2022 como ação de 30 dias). Ligue antes de divulgar e desative em `/admin/` o que não existir mais. Os pontos que recebem vidro vêm de divulgações que precisam ser confirmadas.

## Cadastrar outros pontos de coleta

No admin, abra "Pontos de coleta" → "Adicionar". As coordenadas saem do OpenStreetMap (botão direito no local → "Mostrar endereço"); use ponto decimal. Depois confira no `/busca/mapa/` se o marcador caiu no lugar certo. Os pontos fictícios do comando `carregar_pontos_exemplo` têm "(exemplo)" no nome e saem com `--remover`.

Limites conhecidos: a distância é em linha reta (não por rua) e o mapa usa os tiles públicos do OpenStreetMap, adequados a um projeto acadêmico; para muito tráfego, use um provedor de tiles próprio.

## Estrutura

- `core`: início, contato e a tag de ícones SVG (`{% icone 'pin' %}`).
- `informativo`: sobre nós, como descartar, cuidados, impactos e sustentabilidade.
- `residuos`: `Categoria` e `Material` (carga inicial na migração) e os textos de orientação.
- `busca`: `PontoColeta`, `Avaliacao`, geocodificação, API, mapa e página do ponto.
- `assistente`: chat com IA (`ia.py`), regras (`faq.py`, `identificacao.py`) e foto.
- `contas`: cadastro, login, perfil (foto, bio, público/privado), favoritos, senha, exclusão de conta e avaliações do usuário.

## Pontos da planilha em PDF

`python manage.py carregar_pontos_pdf` cadastra os pontos que não estavam na lista anterior (não precisa de internet).
=======
python manage.py createsuperuser   # opcional: acesso a /admin/
python manage.py runserver
```

Acesse http://127.0.0.1:8000/ — testes: `python manage.py test` (42 testes).

## Páginas implementadas

| Página | URL | App | Observação |
|---|---|---|---|
| Início | `/` | `core` | Hero, "Como funciona", atalho de categorias |
| Mapa | `/busca/mapa/` | `busca` | **Prévia visual** — filtros e lista são mockados (US10-US15 ficam para a Sprint 2) |
| Sobre Nós | `/sobre-nos/` | `informativo` | — |
| Como Descartar | `/como-descartar/` | `informativo` | Categoria + orientação de descarte |
| Cuidados no Descarte | `/cuidados-no-descarte/` | `informativo` | — |
| Impactos Ambientais | `/impactos-ambientais/` | `informativo` | — |
| Sustentabilidade | `/sustentabilidade/` | `informativo` | — |
| Contato | `/contato/` | `core` | Formulário funcional (sem envio real de e-mail) |
| Buscar ponto de coleta | `/busca/` | `busca` | Formulário (US08/US09); resultado é um resumo, sem lista real de pontos |
| Assistente | `/assistente/` | `assistente` | Chat com histórico; resposta ainda é um texto padrão (US17-US19 na Sprint 2) |
| Criar conta / Entrar / Sair | `/contas/cadastro/`, `/contas/entrar/`, `/contas/sair/` | `contas` | Funcional |
| Meu perfil → Visão geral | `/contas/perfil/` | `contas` | Funcional — mostra nome/e-mail reais do usuário logado |
| Meu perfil → Editar perfil, Minhas avaliações, Locais favoritos | `/contas/perfil/...` | `contas` | **Prévia visual** (igual ao "Não funciona" do wireframe) — exigem login, mas ainda não salvam/consultam dados reais |

## Sobre as "prévias visuais"

Algumas telas do wireframe foram marcadas como não funcionais nesta etapa (mapa interativo, editar perfil, avaliações, favoritos). Elas foram implementadas com a mesma aparência final do design, mas com dados fictícios e controles desabilitados — a lógica completa entra nas próximas sprints, junto das histórias de busca geográfica (US10-US15), avaliações (US25-US27) e edição de perfil (US24).

## Design

CSS em `static/css/style.css`, com paleta verde (variáveis `--verde-*` em `:root`). Sem frameworks externos — HTML, CSS e JS puro, para manter o projeto leve e fácil de entender.

## Estrutura

- `core`: início e contato.
- `informativo`: sobre nós, como descartar, cuidados, impactos ambientais e sustentabilidade.
- `residuos`: modelos `Categoria` e `Material` (dados carregados via migração), com admin.
- `busca`: formulário de busca (guarda a escolha na sessão) e mapa (prévia).
- `assistente`: modelo `Mensagem`, com histórico por visitante.
- `contas`: cadastro, login/logout e área "Minha conta".
>>>>>>> a20cde739fef6eee3d649041c4028ed4b16cc23b
