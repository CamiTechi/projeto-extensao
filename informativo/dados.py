"""Conteúdo das páginas informativas. Os níveis de persistência (1 a 5) são só ilustrativos."""

IMPACTOS = {
    "pilhas-e-baterias": ("Metais pesados como chumbo, cádmio e mercúrio não desaparecem: ficam no solo, "
                          "chegam à água e podem se acumular em plantas e animais.", 5,
                          "Leve a pilhas e baterias a um ponto de coleta, mesmo descarregadas."),
    "lixo-eletronico": ("Placas e componentes podem conter chumbo, mercúrio e outros metais tóxicos. "
                        "Jogados fora, também desperdiçam metais que poderiam ser reaproveitados.", 5,
                        "Entregue o aparelho inteiro em um ponto de eletrônicos."),
    "lampadas": ("Lâmpadas fluorescentes têm mercúrio. Quebradas no lixo comum, liberam vapor "
                 "e contaminam o ambiente e quem recolhe o lixo.", 4,
                 "Transporte inteira e entregue em ponto de coleta específico."),
    "vidro": ("O vidro leva muito tempo para se degradar (as estimativas passam de mil anos) e os cacos "
              "ferem quem trabalha na coleta. Já na reciclagem ele pode virar vidro de novo.", 5,
              "Embale os cacos e leve a um ponto que receba vidro."),
    "pet": ("Plásticos podem durar séculos no ambiente e se partem em microplásticos, que chegam a rios, "
            "solo e animais. Reciclar evita esse caminho.", 4,
            "Esvazie, enxágue e entregue na coleta seletiva ou em ecopontos."),
    "aluminio": ("Latas jogadas na natureza demoram muito para se degradar. Recicladas, economizam "
                 "grande parte da energia de produzir alumínio novo.", 4,
                 "Amasse e entregue em cooperativas, ecopontos ou sucatas."),
    "oleo-de-cozinha": ("Na pia, o óleo entope encanamentos e forma uma película na água que atrapalha "
                        "a oxigenação de rios e lagos.", 3,
                        "Guarde em garrafa PET fechada e entregue em ponto de coleta."),
    "remedios-vencidos": ("Resíduos de medicamentos na água ou no solo podem afetar seres vivos, e "
                          "sobras de antibióticos favorecem bactérias resistentes.", 3,
                          "Leve à farmácia ou unidade de saúde com coletor, na embalagem original."),
}

MITOS = [
    ("Pilha descarregada pode ir no lixo comum.", False,
     "Falso. Os metais continuam dentro da pilha, mesmo sem carga."),
    ("Um pouco de óleo na pia não faz mal.", False,
     "Falso. Mesmo pouco óleo se acumula no encanamento e polui a água."),
    ("O alumínio pode ser reciclado várias vezes sem perder qualidade.", True,
     "Verdade. A reciclagem do alumínio pode se repetir muitas vezes."),
    ("Remédio vencido pode ser jogado no vaso sanitário.", False,
     "Falso. Vai parar na água. Leve a uma farmácia ou unidade de saúde com coletor."),
    ("Enxaguar a embalagem antes de descartar ajuda a reciclagem.", True,
     "Verdade. Evita mau cheiro e contaminação de outros recicláveis."),
]

CINCO_RS = [
    ("Repensar", "Será que você precisa mesmo comprar?"),
    ("Recusar", "Diga não a sacolas e descartáveis desnecessários."),
    ("Reduzir", "Consuma só o necessário e evite desperdício."),
    ("Reutilizar", "Dê nova vida a potes, caixas e roupas."),
    ("Reciclar", "Separe e leve cada material ao lugar certo."),
]

DESAFIO = [
    "Separei os recicláveis do lixo comum",
    "Enxaguei as embalagens antes de descartar",
    "Guardei o óleo usado em uma garrafa PET",
    "Levei pilhas ou baterias velhas a um ponto de coleta",
    "Evitei um descartável (sacola, copo ou canudo)",
    "Reutilizei um pote, frasco ou caixa",
    "Ensinei alguém a descartar corretamente",
]

PERGUNTAS = [
    ("O site cobre quais cidades?", "Hoje, os pontos cadastrados são de Cuiabá e Várzea Grande."),
    ("As informações dos pontos estão sempre corretas?", "Reunimos os dados com cuidado, mas horários e locais mudam. Ligue antes de ir e avise a equipe se algo estiver errado."),
    ("Posso sugerir um novo ponto?", "Pode. Use a página Contato para enviar o endereço e os materiais aceitos."),
    ("O assistente substitui a prefeitura?", "Não. Ele orienta, mas pode errar. Na dúvida, confirme com a prefeitura."),
]

INTEGRANTES = [
    ("Bruno Nakatani Conceição", "BC"),
    ("Camila Regina Techi Moreira", "CM"),
    ("Danilo Vinicius Galvão de Morais", "DM"),
]
