// Ouvre WhatsApp avec le message du formulaire déjà écrit. Rien n'est envoyé sans la personne.
(function () {
  var formulaire = document.getElementById("formulaire-whatsapp");
  if (!formulaire) {
    return;
  }

  formulaire.addEventListener("submit", function (evenement) {
    evenement.preventDefault();
    var donnees = new FormData(formulaire);
    var texte = "Bonjour, je m'appelle " + donnees.get("prenom") + ". Je vous écris pour : " + donnees.get("motif") + ".";
    var message = donnees.get("message").trim();
    if (message) {
      texte += "\n\n" + message;
    }
    var adresse = "https://wa.me/" + formulaire.dataset.numero + "?text=" + encodeURIComponent(texte);
    window.open(adresse, "_blank", "noopener");
  });
})();
