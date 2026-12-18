/* ZESA 2026 Stakeholder Satisfaction Survey — client-side behaviour.
   The server re-checks everything; this script makes the rules visible while
   the respondent works, collapses answered sets and autosaves each one.
   Any question may be skipped except those marked data-required (A4). */
(function () {
  "use strict";

  /* ---- Language ---------------------------------------------------------- */
  var texts = {};
  try { texts = JSON.parse(document.getElementById("script-texts").textContent); } catch (e) {}
  /* The text in the page's language, with {placeholders} filled from `vars`. */
  function say(text, vars) {
    return (texts[text] || text).replace(/\{(\w+)\}/g, function (_, k) { return vars[k]; });
  }

  /* ---- Device code (duplicate screening) -------------------------------- */
  var DEVICE_KEY = "zesa_device";
  function readCookie(name) {
    var m = document.cookie.match(new RegExp("(?:^|; )" + name + "=([0-9a-f]{32})"));
    return m ? m[1] : "";
  }
  function newId() {
    var a = new Uint8Array(16);
    window.crypto.getRandomValues(a);
    return Array.prototype.map.call(a, function (b) { return ("0" + b.toString(16)).slice(-2); }).join("");
  }
  var device = "";
  try { device = localStorage.getItem(DEVICE_KEY) || ""; } catch (e) {}
  if (!/^[0-9a-f]{32}$/.test(device)) device = readCookie(DEVICE_KEY) || newId();
  try { localStorage.setItem(DEVICE_KEY, device); } catch (e) {}
  var deviceField = document.getElementById("device_id");
  if (deviceField) deviceField.value = device;

  /* ---- Survey part ------------------------------------------------------- */
  var form = document.getElementById("section-form");
  if (!form) return;

  var sets = Array.prototype.slice.call(form.querySelectorAll(".qset"));
  var nextBtn = document.getElementById("next-btn");
  var remainingEl = document.getElementById("remaining");
  var countEl = document.getElementById("answered-count");
  var percentEl = document.getElementById("survey-percent");
  var fill = document.getElementById("progress-fill");
  var itemsBefore = +form.dataset.itemsBefore || 0;
  var itemsAfter = +form.dataset.itemsAfter || 0;
  var typeParts = qa(form, ".type-part");
  var typeWait = document.getElementById("type-wait");

  function q(el, sel) { return el.querySelector(sel); }
  function qa(el, sel) { return Array.prototype.slice.call(el.querySelectorAll(sel)); }
  function required(set) { return set.hasAttribute("data-required"); }
  function checked(set) { return qa(set, ".q-body input:checked"); }
  function visible(set) { return set.style.display !== "none" && !set.closest("[hidden]"); }
  function labelOf(input) { var s = input.closest("label").querySelector("span:not(.mark):not(.num):not(.word)"); return s ? s.textContent.trim() : input.value; }
  function esc(t) { var d = document.createElement("div"); d.textContent = t; return d.innerHTML; }

  function otherOk(set) {
    var trigger = q(set, "input[data-other]");
    if (!trigger || !trigger.checked) return true;
    var f = q(set, ".other-field input");
    return !!f && f.value.trim() !== "";
  }

  /* How many of this set's questions are answered (grid rows count singly). */
  function answeredItems(set) {
    var t = set.dataset.type;
    if (t === "grid") return qa(set, ".grid-row").filter(function (r) { return r.querySelector("input:checked"); }).length;
    return isComplete(set) ? 1 : 0;
  }

  function isComplete(set) {
    var t = set.dataset.type;
    if (t === "radio") return checked(set).length > 0 && otherOk(set);
    if (t === "checkbox") {
      var n = checked(set).length, min = +set.dataset.min || 1, max = +set.dataset.max || Infinity;
      return n >= min && n <= max && otherOk(set);
    }
    if (t === "text") return q(set, "input, textarea").value.trim() !== "";
    if (t === "depot") {
      var s = q(set, "select");
      return s.value === "__other__" ? q(set, ".other-field input").value.trim() !== "" : s.value !== "";
    }
    if (t === "grid") return answeredItems(set) === qa(set, ".grid-row").length;
    return true;
  }

  function stopSelected() {
    var s = form.querySelector("[data-stop]");
    if (!s) return false;
    var c = q(s, "input:checked");
    return !!c && c.value === s.dataset.stop;
  }

  /* ---- Per-set behaviour ------------------------------------------------- */
  function updateLimits(set) {
    if (set.dataset.type !== "checkbox") return;
    var max = +set.dataset.max, n = checked(set).length;
    var count = q(set, ".count");
    if (count) count.textContent = say("{n} of {max} selected", { n: n, max: max });
    if (max) qa(set, "input[type=checkbox]").forEach(function (b) { b.disabled = !b.checked && n >= max; });
  }

  function updateReveals(set) {
    var other = q(set, ".other-field");
    if (other) {
      var show;
      if (set.dataset.type === "depot") show = q(set, "select").value === "__other__";
      else { var trig = q(set, "input[data-other]"); show = !!(trig && trig.checked); }
      other.hidden = !show;
    }
    qa(set, "[data-reveal-for]").forEach(function (box) {
      var c = q(set, "input[type=radio]:checked");
      box.hidden = !(c && c.value === box.dataset.revealFor);
    });
  }

  /* Page 1: show the questions for the type chosen in A4 and swap them as soon
     as it changes. Inputs in hidden parts are disabled, so they are neither
     autosaved nor submitted, and their answers are dropped on the server. */
  function applyRoute() {
    if (!typeParts.length) return;
    var picked = form.querySelector("input[data-segment]:checked");
    var segment = picked && !stopSelected() ? picked.dataset.segment : "";
    typeParts.forEach(function (part) {
      var show = !!segment && part.dataset.segments.split(" ").indexOf(segment) !== -1;
      if (part.hidden === !show) return;
      part.hidden = !show;
      qa(part, "input, select, textarea").forEach(function (el) { el.disabled = !show; });
      if (show) qa(part, ".qset").forEach(updateLimits);
    });
    if (typeWait) typeWait.hidden = !!segment || stopSelected();
    sets.filter(visible).forEach(function (s, i) { q(s, ".qn").textContent = i + 1; });
  }

  function updateStop() {
    var s = form.querySelector("[data-stop]");
    if (!s) return;
    var stop = stopSelected();
    q(s, ".stop-note").hidden = !stop;
    sets.forEach(function (x) { if (x !== s) x.style.display = stop ? "none" : ""; });
  }

  /* One-line summary shown when a set is collapsed. */
  function summary(set) {
    var t = set.dataset.type;
    if (t === "grid") {
      return qa(set, ".grid-row input:checked").map(function (i) {
        var cls = i.value === "NA" ? "sna" : "s" + i.value;
        return '<span class="sum-chip ' + cls + '" title="' + esc(i.getAttribute("aria-label")) + '">' + (i.value === "NA" ? "N/A" : i.value) + "</span>";
      }).join("");
    }
    if (t === "text") return esc(truncate(q(set, "input, textarea").value.trim(), 110));
    if (t === "depot") {
      var s = q(set, "select");
      return esc(s.value === "__other__" ? q(set, ".other-field input").value.trim() : s.options[s.selectedIndex].text);
    }
    var picked = checked(set);
    if (picked.length && picked[0].closest(".point")) {
      var p = picked[0].closest(".point");
      return '<span class="sum-chip ' + (p.className.match(/s\d|sna/) || [""])[0] + '">' + esc(picked[0].value) + "</span>";
    }
    var parts = picked.map(function (i) {
      var text = labelOf(i);
      if (i.hasAttribute("data-other")) text += ": " + q(set, ".other-field input").value.trim();
      return text;
    });
    return esc(parts.join(", "));
  }
  function truncate(s, n) { return s.length > n ? s.slice(0, n - 1) + "…" : s; }

  function collapse(set) {
    if (!isComplete(set) || stopSelected()) return;
    q(set, ".q-summary-text").innerHTML = summary(set);
    q(set, ".q-summary").hidden = false;
    set.classList.add("collapsed");
  }
  function expand(set, focus) {
    set.classList.remove("collapsed");
    q(set, ".q-summary").hidden = true;
    if (focus) {
      var first = q(set, ".q-body input:checked, .q-body input:not([type=hidden]), .q-body select, .q-body textarea");
      if (first) first.focus({ preventScroll: true });
    }
  }

  /* Sets whose answer is a single tap collapse right away; the rest
     collapse when the respondent moves out of them. */
  var timers = new WeakMap();
  function collapsesOnTap(set, target) {
    var t = set.dataset.type;
    if (t === "grid") return true;
    if (t === "depot") return q(set, "select").value !== "__other__";
    if (t === "radio") {
      if (target && target.closest(".other-field, .reveal")) return false;
      var c = q(set, ".q-body input[type=radio]:checked");
      return !!c && !c.hasAttribute("data-other") && !(set.querySelector("[data-reveal-for]") && c.value === "yes");
    }
    if (t === "checkbox") return set.dataset.min && set.dataset.min === set.dataset.max;
    return false;
  }
  function scheduleCollapse(set, delay) {
    clearTimeout(timers.get(set));
    timers.set(set, setTimeout(function () {
      if (isComplete(set) && !set.contains(document.activeElement && document.activeElement.closest(".other-field, .reveal, textarea, input[type=text], input[type=email], input[type=tel]"))) {
        collapse(set);
        var next = sets.filter(function (s) { return visible(s) && !s.classList.contains("collapsed") && !isComplete(s); })[0];
        if (next) {
          var r = next.getBoundingClientRect();
          if (r.top > window.innerHeight * 0.75) next.scrollIntoView({ behavior: "smooth", block: "start" });
        }
      }
    }, delay));
  }

  /* ---- Autosave ----------------------------------------------------------- */
  var saveTimer = null, dirtySets = new Set();
  function markSaving(set) {
    dirtySets.add(set);
    var st = q(set, ".qset-status");
    st.textContent = say("Saving…");
    st.style.color = "var(--text-muted)";
    clearTimeout(saveTimer);
    saveTimer = setTimeout(save, 700);
  }
  function save() {
    var done = Array.from(dirtySets); dirtySets.clear();
    return fetch(form.dataset.saveUrl, { method: "POST", body: new FormData(form), credentials: "same-origin", headers: { "X-Requested-With": "fetch" } })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function () {
        done.forEach(function (s) { var st = q(s, ".qset-status"); st.textContent = say("Saved"); st.style.color = ""; });
      })
      .catch(function () {
        done.forEach(function (s) { var st = q(s, ".qset-status"); st.textContent = say("Not saved yet"); st.style.color = "var(--warning-800)"; });
      });
  }

  /* Changing language reloads the page, so save what is filled in first. */
  var langNav = document.querySelector(".lang-switch");
  if (langNav) langNav.addEventListener("click", function (e) {
    var link = e.target.closest("a");
    if (!link) return;
    e.preventDefault();
    clearTimeout(saveTimer);
    save().then(function () { window.location.href = link.href; });
  });

  /* ---- Progress and the Next button --------------------------------------- */
  function refresh() {
    var stop = stopSelected();
    var shown = sets.filter(visible);
    var pageItems = 0, pageDone = 0, requiredLeft = 0;
    shown.forEach(function (s) {
      var items = +s.dataset.items || 1, done = answeredItems(s), ok = isComplete(s);
      pageItems += items; pageDone += ok ? items : Math.min(done, items - 1);
      s.classList.toggle("answered", ok);
      if (ok) { s.classList.remove("has-error"); qa(s, ".grid-row.missing").forEach(function (r) { r.classList.remove("missing"); }); }
      else if (required(s)) requiredLeft++;
    });
    var pct = Math.min(100, Math.round(((itemsBefore + pageDone) / (itemsBefore + pageItems + itemsAfter || 1)) * 100));
    if (countEl) countEl.textContent = say("{done} of {total} questions answered on this page", { done: pageDone, total: pageItems });
    if (percentEl) percentEl.textContent = say("{pct}% of the survey complete", { pct: pct });
    if (fill) fill.style.width = pct + "%";

    var ready = stop || requiredLeft === 0;
    nextBtn.setAttribute("aria-disabled", ready ? "false" : "true");
    nextBtn.textContent = stop ? say("Close survey") : nextBtn.dataset.label;
    remainingEl.textContent = ready ? "" : (requiredLeft === 1 ? say("1 required question left on this page") : say("{n} required questions left on this page", { n: requiredLeft }));
  }

  /* ---- Events ------------------------------------------------------------- */
  form.addEventListener("change", function (e) {
    var set = e.target.closest(".qset");
    if (set) {
      updateLimits(set); updateReveals(set); markSaving(set);
      if (collapsesOnTap(set, e.target)) scheduleCollapse(set, 450);
    }
    updateStop(); applyRoute(); refresh();
  });
  form.addEventListener("input", function (e) {
    var set = e.target.closest(".qset");
    if (e.target.tagName === "TEXTAREA" && set) {
      var c = q(set, "[data-count]");
      if (c) c.textContent = e.target.value.length;
    }
    if (set && e.type === "input" && e.target.matches("input[type=text], input[type=email], input[type=tel], textarea")) markSaving(set);
    refresh();
  });
  // Typed answers collapse when focus leaves the set.
  form.addEventListener("focusout", function (e) {
    var set = e.target.closest(".qset");
    if (!set) return;
    setTimeout(function () {
      if (!set.contains(document.activeElement) && isComplete(set) && !set.classList.contains("collapsed")) collapse(set);
    }, 120);
  });
  form.addEventListener("click", function (e) {
    var sum = e.target.closest(".q-summary");
    if (sum) { expand(sum.closest(".qset"), true); return; }
    var na = e.target.closest("[data-na-all]");
    if (na) {
      var set = na.closest(".qset");
      qa(set, 'input[value="NA"]').forEach(function (r) { r.checked = true; });
      set.dispatchEvent(new Event("change", { bubbles: true }));
    }
  });

  form.addEventListener("submit", function (e) {
    if (stopSelected()) { nextBtn.setAttribute("aria-disabled", "true"); return; }
    var missing = sets.filter(function (s) { return visible(s) && required(s) && !isComplete(s); });
    if (missing.length) {
      e.preventDefault();
      missing.forEach(function (s) {
        expand(s, false);
        s.classList.add("has-error");
      });
      missing[0].scrollIntoView({ behavior: "smooth", block: "start" });
      return;
    }
    nextBtn.setAttribute("aria-disabled", "true");
    nextBtn.textContent = say("Saving…");
    setTimeout(function () { nextBtn.disabled = true; }, 0);
  });

  /* ---- Start-up: restore state, collapse what is already answered -------- */
  sets.forEach(function (s) {
    updateLimits(s); updateReveals(s);
    if (isComplete(s) && !s.classList.contains("has-error")) { collapse(s); q(s, ".qset-status").textContent = say("Saved"); }
  });
  typeParts.forEach(function (part) {
    if (part.hidden) qa(part, "input, select, textarea").forEach(function (el) { el.disabled = true; });
  });
  updateStop(); applyRoute(); refresh();
})();
