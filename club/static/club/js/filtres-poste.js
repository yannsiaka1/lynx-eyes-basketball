// Filtre les cartes de l'effectif par poste. Sans JavaScript, tous les joueurs restent visibles.
(function () {
  var filtres = document.getElementById("filtres-poste");
  if (!filtres) {
    return;
  }
  var boutons = filtres.querySelectorAll("button");
  var cartes = document.querySelectorAll(".grille-joueurs .carte-joueur");

  filtres.hidden = false;

  boutons.forEach(function (bouton) {
    bouton.addEventListener("click", function () {
      var groupe = bouton.dataset.groupe;
      boutons.forEach(function (autre) {
        autre.setAttribute("aria-pressed", autre === bouton ? "true" : "false");
      });
      cartes.forEach(function (carte) {
        carte.hidden = groupe !== "" && carte.dataset.groupe !== groupe;
      });
    });
  });
})();
