(function () {
  var el = document.getElementById("mapa-inicio");
  var mapa = L.map(el, { scrollWheelZoom: false }).setView(
    [parseFloat(el.dataset.lat), parseFloat(el.dataset.lng)],
    parseInt(el.dataset.zoom, 10)
  );
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    referrerPolicy: "strict-origin-when-cross-origin",
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
  }).addTo(mapa);

  fetch(el.dataset.urlPontos)
    .then(function (r) { return r.json(); })
    .then(function (dados) {
      dados.pontos.forEach(function (p) {
        var link = document.createElement("a");
        link.href = p.url;
        link.textContent = p.nome;
        L.marker([p.latitude, p.longitude]).addTo(mapa).bindPopup(link);
      });
    })
    .catch(function () {});
})();
