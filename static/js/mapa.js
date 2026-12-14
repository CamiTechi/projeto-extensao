(function () {
  var form = document.getElementById("form-mapa");
  if (!form) return;

  var urlPontos = form.dataset.urlPontos;
  var urlMateriais = form.dataset.urlMateriais; // ".../categorias/0/materiais/"
  var selCategoria = document.getElementById("filtro-categoria");
  var selMaterial = document.getElementById("filtro-material");
  var inputCep = document.getElementById("filtro-cep");
  var selOrdem = document.getElementById("ordem");
  var status = document.getElementById("status-mapa");
  var resumo = document.getElementById("resumo-lista");
  var aviso = document.getElementById("aviso-lista");
  var lista = document.getElementById("lista-pontos");

  var mapa = L.map("mapa-pontos").setView(
    [parseFloat(form.dataset.centroLat), parseFloat(form.dataset.centroLng)],
    parseInt(form.dataset.zoom, 10)
  );
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    referrerPolicy: "strict-origin-when-cross-origin",
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
  }).addTo(mapa);
  var camada = L.layerGroup().addTo(mapa);

  var coordsAtuais = null; // {lat, lng} quando o usuário usa a localização do navegador

  function criar(tag, texto, classe) {
    var el = document.createElement(tag);
    if (texto) el.textContent = texto;
    if (classe) el.className = classe;
    return el;
  }

  function carregarMateriais(categoriaId, materialSelecionado) {
    selMaterial.innerHTML = "";
    var padrao = document.createElement("option");
    padrao.value = "";
    padrao.textContent = "Todos os materiais";
    selMaterial.appendChild(padrao);
    if (!categoriaId) return Promise.resolve();
    return fetch(urlMateriais.replace("/0/", "/" + categoriaId + "/"))
      .then(function (r) { return r.json(); })
      .then(function (dados) {
        dados.materiais.forEach(function (m) {
          var opt = document.createElement("option");
          opt.value = m.id;
          opt.textContent = m.nome;
          if (String(m.id) === String(materialSelecionado)) opt.selected = true;
          selMaterial.appendChild(opt);
        });
      });
  }

  function montarParametros() {
    var p = new URLSearchParams();
    if (selCategoria.value) p.set("categoria", selCategoria.value);
    if (selMaterial.value) p.set("material", selMaterial.value);
    var cep = inputCep.value.trim();
    if (cep) {
      p.set("cep", cep);
    } else if (coordsAtuais) {
      p.set("lat", coordsAtuais.lat);
      p.set("lng", coordsAtuais.lng);
    }
    p.set("ordem", selOrdem.value);
    return p;
  }

  function lerCookie(nome) {
    var par = document.cookie.split("; ").find(function (c) { return c.indexOf(nome + "=") === 0; });
    return par ? decodeURIComponent(par.split("=")[1]) : "";
  }

  // Botão de favoritar (só para quem está logado). Alterna no servidor sem recarregar a página.
  function botaoFavorito(ponto) {
    var botao = criar("button", "", "botao botao--secundario botao-favorito");
    botao.type = "button";
    function atualizar() {
      botao.setAttribute("aria-pressed", ponto.favorito ? "true" : "false");
      botao.textContent = ponto.favorito ? "♥ Favorito" : "♡ Favoritar";
    }
    atualizar();
    botao.addEventListener("click", function () {
      botao.disabled = true;
      fetch(ponto.url_favorito, {
        method: "POST",
        headers: { "X-CSRFToken": lerCookie("csrftoken"), "X-Requested-With": "fetch" },
        credentials: "same-origin"
      })
        .then(function (r) { if (!r.ok) throw new Error(); return r.json(); })
        .then(function (d) { ponto.favorito = d.favorito; atualizar(); })
        .catch(function () { status.textContent = "Não foi possível atualizar seus favoritos agora."; })
        .then(function () { botao.disabled = false; });
    });
    return botao;
  }

  function popup(ponto) {
    var div = criar("div");
    div.appendChild(criar("strong", ponto.nome));
    div.appendChild(criar("br"));
    div.appendChild(document.createTextNode(ponto.endereco));
    if (ponto.distancia_texto) {
      div.appendChild(criar("br"));
      div.appendChild(document.createTextNode("Distância: " + ponto.distancia_texto));
    }
    div.appendChild(criar("br"));
    var link = criar("a", "Ver detalhes");
    link.href = ponto.url;
    div.appendChild(link);
    return div;
  }

  function desenhar(dados) {
    camada.clearLayers();
    lista.innerHTML = "";
    var limites = [];

    if (dados.origem) {
      var o = dados.origem;
      L.circleMarker([o.latitude, o.longitude], {
        radius: 9, color: "#1b5e20", weight: 3, fillColor: "#ffffff", fillOpacity: 1
      }).addTo(camada).bindPopup(o.rotulo || "Você está aqui");
      limites.push([o.latitude, o.longitude]);
    }

    if (dados.aviso) { aviso.textContent = dados.aviso; aviso.hidden = false; }
    else { aviso.hidden = true; }

    if (!dados.pontos.length) {
      resumo.textContent = "Nenhum ponto de coleta encontrado para esse filtro. Tente outro material ou categoria.";
      if (limites.length) mapa.setView(limites[0], 14);
      return;
    }
    resumo.textContent = dados.total + (dados.total === 1 ? " ponto encontrado" : " pontos encontrados") +
      (dados.origem ? ", a partir da sua localização." : ".");

    dados.pontos.forEach(function (p) {
      var marcador = L.marker([p.latitude, p.longitude]).addTo(camada).bindPopup(popup(p));
      limites.push([p.latitude, p.longitude]);

      var linha = criar("div", "", "linha-ponto");
      var info = criar("div", "", "linha-ponto__info");
      info.appendChild(criar("strong", p.nome));
      info.appendChild(criar("span", p.endereco + (p.bairro ? " — " + p.bairro : "")));
      if (p.horario) info.appendChild(criar("span", p.horario, "texto-suave"));
      linha.appendChild(info);
      if (p.distancia_texto) linha.appendChild(criar("div", p.distancia_texto, "linha-ponto__distancia"));
      if (p.materiais.length) linha.appendChild(criar("div", p.materiais.join(", "), "linha-ponto__categorias"));
      var ver = criar("a", "Ver detalhes", "botao");
      ver.href = p.url;
      linha.appendChild(ver);
      var foco = criar("button", "Ver no mapa", "botao botao--secundario");
      foco.type = "button";
      foco.addEventListener("click", function () {
        mapa.setView([p.latitude, p.longitude], 16);
        marcador.openPopup();
        document.getElementById("mapa-pontos").scrollIntoView({ behavior: "smooth", block: "center" });
      });
      linha.appendChild(foco);
      if (dados.logado) linha.appendChild(botaoFavorito(p));
      lista.appendChild(linha);
    });

    if (limites.length === 1) mapa.setView(limites[0], 15);
    else mapa.fitBounds(limites, { padding: [40, 40], maxZoom: 16 });
  }

  function buscar() {
    status.textContent = "Buscando...";
    resumo.textContent = "Buscando pontos...";
    return fetch(urlPontos + "?" + montarParametros().toString())
      .then(function (r) { return r.json().then(function (d) { return { ok: r.ok, dados: d }; }); })
      .then(function (res) {
        if (!res.ok) {
          status.textContent = res.dados.erro || "Não foi possível buscar agora.";
          resumo.textContent = "";
          return;
        }
        status.textContent = "";
        desenhar(res.dados);
      })
      .catch(function () {
        status.textContent = "Erro de conexão. Verifique sua internet e tente de novo.";
      });
  }

  selCategoria.addEventListener("change", function () { carregarMateriais(selCategoria.value, ""); });
  selOrdem.addEventListener("change", buscar);
  inputCep.addEventListener("input", function () { if (inputCep.value) coordsAtuais = null; });
  form.addEventListener("submit", function (evento) { evento.preventDefault(); buscar(); });

  document.getElementById("btn-localizacao").addEventListener("click", function () {
    if (!navigator.geolocation) {
      status.textContent = "Seu navegador não suporta localização. Digite o CEP.";
      return;
    }
    status.textContent = "Obtendo localização...";
    navigator.geolocation.getCurrentPosition(
      function (pos) {
        coordsAtuais = { lat: pos.coords.latitude, lng: pos.coords.longitude };
        inputCep.value = "";
        buscar();
      },
      function () { status.textContent = "Não foi possível obter a localização. Digite o CEP."; }
    );
  });

  // Estado inicial: aceita ?categoria=&material=&cep=&lat=&lng= (vindo do formulário de busca).
  var q = new URLSearchParams(window.location.search);
  if (q.get("lat") && q.get("lng")) coordsAtuais = { lat: q.get("lat"), lng: q.get("lng") };
  if (q.get("cep")) inputCep.value = q.get("cep");
  if (q.get("categoria")) selCategoria.value = q.get("categoria");
  carregarMateriais(selCategoria.value, q.get("material") || "").then(buscar);
})();
