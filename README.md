# EcoDescarte (DescarteAqui) — Sprint 1 (Django)

Plataforma de descarte de resíduos — Projeto de Extensão I.
Implementação segue o design definido no Balsamiq do time.

## Como rodar

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate           # cria o banco e carrega as 8 categorias / 39 materiais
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
