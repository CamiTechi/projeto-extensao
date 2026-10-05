(function () {
  var form = document.getElementById("form-busca");
  if (!form) return;

  var selCategoria = document.getElementById("id_categoria");
  var selMaterial = document.getElementById("id_material");
  var urlModelo = form.dataset.urlMateriais; // ".../categorias/0/materiais/"

  function carregarMateriais(categoriaId, materialSelecionado) {
    selMaterial.innerHTML = '<option value="">Selecione o material</option>';
    if (!categoriaId) return;
    fetch(urlModelo.replace("/0/", "/" + categoriaId + "/"))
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

  selCategoria.addEventListener("change", function () {
    carregarMateriais(selCategoria.value, "");
  });
  if (selCategoria.value && selMaterial.options.length <= 1) {
    carregarMateriais(selCategoria.value, selMaterial.value);
  }

  var btn = document.getElementById("btn-localizacao");
  var status = document.getElementById("status-localizacao");
  var lat = document.getElementById("id_latitude");
  var lng = document.getElementById("id_longitude");

  btn.addEventListener("click", function () {
    if (!navigator.geolocation) {
      status.textContent = "Seu navegador não suporta localização. Digite o CEP.";
      return;
    }
    status.textContent = "Obtendo localização...";
    navigator.geolocation.getCurrentPosition(
      function (pos) {
        lat.value = pos.coords.latitude;
        lng.value = pos.coords.longitude;
        status.textContent = "Localização atual capturada ✔";
      },
      function () {
        status.textContent = "Não foi possível obter a localização. Digite o CEP.";
      }
    );
  });
})();
