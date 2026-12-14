(function () {
  var quiz = document.getElementById("quiz");
  var mitos = JSON.parse(quiz.dataset.mitos);
  var i = 0, acertos = 0;
  var pergunta = document.getElementById("quiz-pergunta");
  var retorno = document.getElementById("quiz-retorno");
  var botoes = document.getElementById("quiz-botoes");
  var proxima = document.getElementById("quiz-proxima");

  function mostrar() {
    retorno.textContent = "";
    proxima.hidden = true;
    botoes.hidden = false;
    pergunta.textContent = (i + 1) + "/" + mitos.length + ": " + mitos[i].t;
  }
  botoes.addEventListener("click", function (ev) {
    var b = ev.target.closest("button");
    if (!b) return;
    var certo = (b.dataset.resp === "true") === mitos[i].v;
    if (certo) acertos++;
    retorno.textContent = (certo ? "Acertou! " : "Quase! ") + mitos[i].e;
    botoes.hidden = true;
    proxima.hidden = false;
    proxima.textContent = i === mitos.length - 1 ? "Ver resultado" : "Próxima";
  });
  var fim = false;
  proxima.addEventListener("click", function () {
    if (fim) { fim = false; i = 0; acertos = 0; return mostrar(); }
    i++;
    if (i < mitos.length) return mostrar();
    fim = true;
    pergunta.textContent = "Você acertou " + acertos + " de " + mitos.length + ".";
    retorno.textContent = "";
    proxima.textContent = "Jogar de novo";
  });
  mostrar();
})();
