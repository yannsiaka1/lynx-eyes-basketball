// Comportements communs à toutes les pages : menu sur téléphone, barre du haut au défilement,
// apparition des blocs à l'écran et compteurs des chiffres.
// Sans JavaScript, tout reste visible et le menu s'affiche en entier.
(function () {
  var racine = document.documentElement;
  var mouvementReduit = window.matchMedia("(prefers-reduced-motion: reduce)");

  document.addEventListener("DOMContentLoaded", function () {
    initialiserMenu();
    initialiserEntete();
    initialiserApparitions();
    document.querySelectorAll(".hero [data-compteur]").forEach(compter);
  });

  // Menu sur téléphone : le bouton ouvre et ferme le panneau, Échap et un lien le ferment.
  function initialiserMenu() {
    var bouton = document.querySelector(".bouton-menu");
    var panneau = document.getElementById("menu-principal");
    if (!bouton || !panneau) {
      return;
    }

    function basculer(ouvrir) {
      bouton.setAttribute("aria-expanded", ouvrir ? "true" : "false");
      racine.classList.toggle("menu-ouvert", ouvrir);
    }

    bouton.addEventListener("click", function () {
      basculer(bouton.getAttribute("aria-expanded") !== "true");
    });
    panneau.addEventListener("click", function (evenement) {
      if (evenement.target.closest("a")) {
        basculer(false);
      }
    });
    document.addEventListener("keydown", function (evenement) {
      if (evenement.key === "Escape" && racine.classList.contains("menu-ouvert")) {
        basculer(false);
        bouton.focus();
      }
    });
    window.matchMedia("(min-width: 64rem)").addEventListener("change", function () {
      basculer(false);
    });
  }

  // La barre du haut reste visible ; elle prend un fond plein et une ombre dès qu'on a défilé.
  function initialiserEntete() {
    var entete = document.getElementById("entete");
    if (!entete) {
      return;
    }
    var attente = false;
    function mettreAJour() {
      entete.classList.toggle("est-defile", window.scrollY > 8);
      attente = false;
    }
    window.addEventListener("scroll", function () {
      if (!attente) {
        attente = true;
        window.requestAnimationFrame(mettreAJour);
      }
    }, { passive: true });
    mettreAJour();
  }

  // Les blocs marqués data-reveal montent en fondu quand ils entrent à l'écran ;
  // les enfants d'un data-reveal-groupe arrivent l'un après l'autre.
  function initialiserApparitions() {
    var groupes = document.querySelectorAll("[data-reveal-groupe]");
    groupes.forEach(function (groupe) {
      Array.prototype.forEach.call(groupe.children, function (enfant, rang) {
        enfant.setAttribute("data-reveal", "");
        enfant.style.setProperty("--rang", Math.min(rang, 8));
      });
    });

    var blocs = document.querySelectorAll("[data-reveal]");
    if (mouvementReduit.matches || !("IntersectionObserver" in window)) {
      blocs.forEach(montrer);
      return;
    }

    var observateur = new IntersectionObserver(function (entrees) {
      entrees.forEach(function (entree) {
        if (entree.isIntersecting) {
          montrer(entree.target);
          observateur.unobserve(entree.target);
        }
      });
    }, { rootMargin: "0px 0px -10% 0px", threshold: 0.1 });

    blocs.forEach(function (bloc) {
      racine.classList.add("apparitions");
      observateur.observe(bloc);
    });
  }

  function montrer(bloc) {
    bloc.classList.add("est-visible");
    bloc.querySelectorAll("[data-compteur]").forEach(compter);
    if (bloc.hasAttribute("data-compteur")) {
      compter(bloc);
    }
  }

  // Les chiffres montent de 0 à leur valeur en un peu plus d'une seconde.
  function compter(element) {
    var cible = parseInt(element.getAttribute("data-compteur"), 10);
    if (isNaN(cible) || cible <= 0 || mouvementReduit.matches || element.dataset.compte) {
      return;
    }
    element.dataset.compte = "oui";
    var duree = 1200;
    var depart = null;
    function etape(instant) {
      if (depart === null) {
        depart = instant;
      }
      var avance = Math.min((instant - depart) / duree, 1);
      var adouci = 1 - Math.pow(1 - avance, 3);
      element.textContent = Math.round(cible * adouci);
      if (avance < 1) {
        window.requestAnimationFrame(etape);
      }
    }
    window.requestAnimationFrame(etape);
  }
})();
