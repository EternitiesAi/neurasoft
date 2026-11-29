// Email signup for Neurasoft articles and the newsletter. Posts to /api/subscribe (a Pages Function); no third-party script.
(function () {
  var messages = {
    invalid_email: "That email address does not look right. Please check it.",
    consent_required: "Please tick the box to agree to receive the emails.",
    no_topic: "Choose at least one: new articles or the newsletter.",
    rate_limited: "Too many sign-ups from here just now. Please try again in an hour.",
    unavailable: "Sign-up is resting for a moment. Please try again later, or use the RSS feed."
  };
  document.querySelectorAll("form[data-subscribe]").forEach(function (form) {
    var status = form.querySelector(".subscribe-status");
    var button = form.querySelector("button[type=submit]");
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var data = {
        email: form.email.value,
        articles: form.articles.checked,
        newsletter: form.newsletter.checked,
        consent: form.consent.checked,
        website: form.website.value,
        source: form.getAttribute("data-source") || ""
      };
      if (!data.consent) { status.textContent = messages.consent_required; return; }
      button.disabled = true;
      status.textContent = "Subscribing…";
      fetch("/api/subscribe", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(data) })
        .then(function (r) { return r.json().catch(function () { return { ok: false, error: "unavailable" }; }); })
        .then(function (res) {
          if (res.ok) {
            form.classList.add("is-done");
            status.textContent = "Thank you. You are on the list, and the next one will find you.";
          } else {
            status.textContent = messages[res.error] || messages.unavailable;
            button.disabled = false;
          }
        })
        .catch(function () { status.textContent = messages.unavailable; button.disabled = false; });
    });
  });
})();
