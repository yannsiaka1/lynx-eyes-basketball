// Compte à rebours avant le prochain match, mis à jour chaque seconde.
(function () {
  var compte = document.querySelector(".compte[data-debut]");
  if (!compte) {
    return;
  }

  var debut = new Date(compte.dataset.debut).getTime();

  function deuxChiffres(nombre) {
    return String(nombre).padStart(2, "0");
  }

  function mettreAJour() {
    var reste = Math.max(0, Math.floor((debut - Date.now()) / 1000));
    var valeurs = {
      jours: Math.floor(reste / 86400),
      heures: Math.floor((reste % 86400) / 3600),
      minutes: Math.floor((reste % 3600) / 60),
      secondes: reste % 60,
    };
    Object.keys(valeurs).forEach(function (unite) {
      compte.querySelector('[data-unite="' + unite + '"]').textContent = deuxChiffres(valeurs[unite]);
    });
    if (reste === 0) {
      clearInterval(minuteur);
    }
  }

  var minuteur = setInterval(mettreAJour, 1000);
  mettreAJour();
})();
