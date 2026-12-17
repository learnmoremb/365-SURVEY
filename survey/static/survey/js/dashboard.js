/* ZESA results dashboard: small SVG chart templates, no outside libraries.
   Data comes from the json_script block "dash-data" (survey/analytics.py).
   Every chart has a hover tooltip and a "Show as table" view. */
(function () {
  "use strict";

  var DATA = JSON.parse(document.getElementById("dash-data").textContent);
  var NS = "http://www.w3.org/2000/svg";
  // Fills light enough to need dark text on top.
  var LIGHT = { s2: 1, s3: 1, s4: 1, sna: 1, muted: 1, c4: 1 };

  /* ---- helpers --------------------------------------------------------- */
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function svgEl(tag, attrs, parent) {
    var n = document.createElementNS(NS, tag);
    for (var k in attrs) if (attrs[k] != null) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }
  function text(parent, x, y, str, cls, anchor) {
    var t = svgEl("text", { x: x, y: y, "class": cls || "lbl", "text-anchor": anchor || "start" }, parent);
    t.textContent = str;
    return t;
  }
  function newSvg(el, w, h) {
    el.innerHTML = "";
    return svgEl("svg", { viewBox: "0 0 " + w + " " + h, width: w, height: h, role: "img" }, el);
  }
  function fmt(v, d) { return v == null ? "–" : (+v).toLocaleString("en-GB", { maximumFractionDigits: d == null ? 1 : d }); }
  function pct(part, whole) { return whole ? Math.round(1000 * part / whole) / 10 : 0; }
  function sum(arr, key) { return arr.reduce(function (s, x) { return s + (+x[key] || 0); }, 0); }
  function bandCls(v) {
    if (v == null) return "sna";
    for (var i = 0; i < DATA.bands.length; i++) if (v >= DATA.bands[i].from) return DATA.bands[i].cls;
    return "s1";
  }
  function bandLabel(v) {
    if (v == null) return "No data";
    for (var i = 0; i < DATA.bands.length; i++) if (v >= DATA.bands[i].from) return DATA.bands[i].label;
    return "Critical";
  }
  /* Rounded data-end, square at the baseline (horizontal bar). */
  function hbarPath(x, y, w, h, r) {
    r = Math.min(r, w, h / 2);
    if (w <= 0) return "";
    return "M" + x + "," + y + "h" + (w - r) + "a" + r + "," + r + " 0 0 1 " + r + "," + r +
      "v" + (h - 2 * r) + "a" + r + "," + r + " 0 0 1 " + -r + "," + r + "h" + -(w - r) + "z";
  }
  function vbarPath(x, y, w, h, r) {
    r = Math.min(r, h, w / 2);
    if (h <= 0) return "";
    return "M" + x + "," + (y + h) + "v" + -(h - r) + "a" + r + "," + r + " 0 0 1 " + r + "," + -r +
      "h" + (w - 2 * r) + "a" + r + "," + r + " 0 0 1 " + r + "," + r + "v" + (h - r) + "z";
  }
  function wrapWords(str, maxChars) {
    var words = String(str).split(" "), lines = [], line = "";
    words.forEach(function (w) {
      if ((line + " " + w).trim().length > maxChars && line) { lines.push(line); line = w; }
      else line = (line + " " + w).trim();
    });
    if (line) lines.push(line);
    return lines;
  }
  function niceStep(max) {
    var p = Math.pow(10, Math.floor(Math.log10(max))), n = max / p;
    return (n <= 2 ? 0.5 : n <= 5 ? 1 : 2) * p;
  }
  function empty(el, msg) { el.innerHTML = '<p class="empty">' + esc(msg || "No answers yet.") + "</p>"; }
  function legend(el, items) {
    var ul = document.createElement("ul");
    ul.className = "legend";
    items.forEach(function (it) {
      var li = document.createElement("li");
      li.innerHTML = '<svg width="10" height="10" aria-hidden="true"><rect width="10" height="10" rx="2" class="fill-' + it.cls + '"></rect></svg>' + esc(it.label);
      ul.appendChild(li);
    });
    el.appendChild(ul);
  }
  function tableView(el, head, rows) {
    var d = document.createElement("details");
    d.className = "table-toggle";
    var html = "<summary>Show as table</summary><div class='table-wrap'><table><thead><tr>";
    head.forEach(function (h, i) { html += "<th" + (i ? " class='num'" : "") + ">" + esc(h) + "</th>"; });
    html += "</tr></thead><tbody>";
    rows.forEach(function (r) {
      html += "<tr>" + r.map(function (c, i) { return "<td" + (i ? " class='num'" : "") + ">" + esc(c) + "</td>"; }).join("") + "</tr>";
    });
    d.innerHTML = html + "</tbody></table></div>";
    el.appendChild(d);
  }

  /* ---- tooltip --------------------------------------------------------- */
  var tip = document.createElement("div");
  tip.className = "dash-tip";
  tip.hidden = true;
  document.body.appendChild(tip);
  function showTip(evt, html) {
    tip.innerHTML = html;
    tip.hidden = false;
    var x = evt.clientX + 14, y = evt.clientY + 14;
    var r = tip.getBoundingClientRect();
    if (x + r.width > window.innerWidth - 8) x = evt.clientX - r.width - 14;
    if (y + r.height > window.innerHeight - 8) y = evt.clientY - r.height - 14;
    tip.style.left = x + "px";
    tip.style.top = y + "px";
  }
  function hideTip() { tip.hidden = true; }
  function hover(node, html) {
    node.addEventListener("mousemove", function (e) { showTip(e, typeof html === "function" ? html(e) : html); });
    node.addEventListener("mouseleave", hideTip);
  }

  /* ---- horizontal bars: label above each bar, value at the tip ---------- */
  function hbars(el, rows, o) {
    o = o || {};
    if (!rows.length || !rows.some(function (r) { return r.value != null && r.value > 0; })) return empty(el);
    var W = Math.max(280, el.clientWidth), rowH = 38, top = 4;
    var H = top + rows.length * rowH + (o.axis ? 18 : 0) + (o.ref ? 16 : 0);
    var svg = newSvg(el, W, H);
    var right = rows.some(function (r) { return r.dot; }) ? 70 : 56, plotW = W - right;
    var max = o.max || Math.max.apply(null, rows.map(function (r) { return r.value || 0; })) || 1;
    if (o.ref && !o.max) max = Math.max(max, o.ref.value * 1.15);
    if (o.axis) {
      var g = svgEl("g", { "class": "grid" }, svg);
      [0, 25, 50, 75, 100].forEach(function (t) {
        var x = plotW * t / max;
        svgEl("line", { x1: x, x2: x, y1: top, y2: H - 18 }, g);
        text(svg, x, H - 4, t, "tick", t === 0 ? "start" : t === 100 ? "end" : "middle");
      });
    }
    rows.forEach(function (r, i) {
      var y = top + i * rowH;
      var label = r.label + (r.sub ? "  ·  " + r.sub : "");
      var maxChars = Math.floor(W / 6.4);
      text(svg, 0, y + 12, label.length > maxChars ? label.slice(0, maxChars - 1) + "…" : label, "row-label");
      var w = r.value == null ? 0 : Math.max(2, plotW * r.value / max);
      var cls = r.cls || o.cls || "primary";
      var by = y + 19, bh = 12;
      var hit = svgEl("rect", { x: 0, y: y, width: W, height: rowH, "class": "hit" }, svg);
      // Lucid-style: a pale full-length track with a rounded bar on top.
      svgEl("rect", { x: 0, y: by, width: plotW, height: bh, rx: bh / 2, "class": "track" }, svg);
      if (w) svgEl("rect", { x: 0, y: by, width: Math.max(bh, w), height: bh, rx: bh / 2, "class": "mark fill-" + cls }, svg);
      text(svg, W, by + 10, r.value == null ? "–" : fmt(r.value, o.digits) + (o.suffix || ""), "lbl-value", "end");
      // The score's meaning (Excellent … Critical) as a coloured dot beside the value.
      if (r.dot) svgEl("circle", { cx: plotW + 12, cy: by + bh / 2, r: 4.5, "class": "fill-" + r.dot }, svg);
      hover(hit, "<strong>" + esc(r.label) + "</strong>" + (o.tip ? o.tip(r) : fmt(r.value, o.digits) + (o.suffix || "")));
    });
    if (o.ref) {
      var rx = plotW * o.ref.value / max;
      svgEl("line", { x1: rx, x2: rx, y1: top, y2: H - 14, "class": "ref" }, svg);
      text(svg, rx + 4, H - 2, o.ref.label, "lbl");
    }
    if (o.table !== false) tableView(el, o.head || ["Item", "Value"], rows.map(function (r) {
      return [r.label, fmt(r.value, o.digits) + (o.suffix || "")].concat(o.extra ? o.extra(r) : []);
    }));
  }

  /* ---- paired bars: two groups per item, each on its own track -------- */
  function pairs(el, rows, series, o) {
    o = o || {};
    if (!rows.some(function (r) { return series.some(function (s) { return r[s.key] != null; }); })) return empty(el);
    var W = Math.max(280, el.clientWidth), bh = 8, gap = 4, rowH = 18 + series.length * (bh + gap) + 12;
    var svg = newSvg(el, W, rows.length * rowH);
    var right = 48, plotW = W - right, max = o.max || 100;
    rows.forEach(function (r, i) {
      var y = i * rowH;
      text(svg, 0, y + 12, r.label, "row-label");
      var hit = svgEl("rect", { x: 0, y: y, width: W, height: rowH, "class": "hit" }, svg);
      series.forEach(function (s, j) {
        var by = y + 18 + j * (bh + gap), v = r[s.key];
        svgEl("rect", { x: 0, y: by, width: plotW, height: bh, rx: bh / 2, "class": "track" }, svg);
        if (v != null) svgEl("rect", { x: 0, y: by, width: Math.max(bh, plotW * v / max), height: bh, rx: bh / 2, "class": "mark fill-" + s.cls }, svg);
        text(svg, W, by + 8, fmt(v), "lbl-value small", "end");
      });
      hover(hit, "<strong>" + esc(r.label) + "</strong>" + series.map(function (s) {
        return esc(s.label) + ": " + fmt(r[s.key]);
      }).join("<br>"));
    });
    legend(el, series.map(function (s) { return { label: s.label, cls: s.cls }; }));
    tableView(el, ["Item"].concat(series.map(function (s) { return s.label; })), rows.map(function (r) {
      return [r.label].concat(series.map(function (s) { return fmt(r[s.key]); }));
    }));
  }

  /* ---- progress ring for a single 0-100 figure (KPI tiles) -------------- */
  function ring(el) {
    var v = el.getAttribute("data-value");
    v = v === "" || v == null ? null : +v;
    var S = 64, R = 26, sw = 8, c = 2 * Math.PI * R;
    el.innerHTML = "";
    var svg = svgEl("svg", { viewBox: "0 0 " + S + " " + S, width: S, height: S, "aria-hidden": "true" }, el);
    svgEl("circle", { cx: S / 2, cy: S / 2, r: R, fill: "none", "stroke-width": sw, "class": "track-ring" }, svg);
    if (v != null) {
      var arc = svgEl("circle", { cx: S / 2, cy: S / 2, r: R, fill: "none", "stroke-width": sw, "stroke-linecap": "round",
        "stroke-dasharray": (c * Math.max(0, Math.min(100, v)) / 100) + " " + c,
        transform: "rotate(-90 " + S / 2 + " " + S / 2 + ")", "class": "ring-" + (el.getAttribute("data-cls") || bandCls(v)) }, svg);
      arc.setAttribute("stroke", "currentColor");
    }
  }

  /* ---- 100% stacked bars (rating mix, NPS, compared with last year) ---- */
  function stacks(el, rows, o) {
    o = o || {};
    rows = rows.filter(function (r) { return sum(r.parts, "value") > 0; });
    if (!rows.length) return empty(el);
    var W = Math.max(280, el.clientWidth), labelled = rows.length > 1 || o.label;
    var rowH = labelled ? 42 : 24, bh = 18;
    var svg = newSvg(el, W, rows.length * rowH);
    rows.forEach(function (r, i) {
      var y = i * rowH, total = sum(r.parts, "value"), x = 0;
      if (labelled) text(svg, 0, y + 12, r.label + (o.score ? "  ·  " + o.score(r) : ""), "row-label");
      var by = labelled ? y + 18 : y + 2;
      var visible = r.parts.filter(function (p) { return p.value > 0; });
      var gaps = (visible.length - 1) * 2;
      visible.forEach(function (p, j) {
        var w = (W - gaps) * p.value / total;
        var first = j === 0, last = j === visible.length - 1;
        var mark = svgEl("rect", { x: x, y: by, width: Math.max(0, w), height: bh, "class": "mark fill-" + p.cls,
          rx: first || last ? 4 : 0 }, svg);
        if (!first && !last) mark.setAttribute("rx", 0);
        var share = pct(p.value, total);
        if (w > 34) text(svg, x + w / 2, by + 13, Math.round(share) + "%", "lbl-in" + (LIGHT[p.cls] ? " dark" : ""), "middle");
        hover(mark, "<strong>" + esc(r.label || "") + "</strong>" + esc(p.label) + ": " + fmt(share) + "% (" + fmt(p.value, 0) + ")");
        x += w + 2;
      });
    });
    if (o.legend !== false) legend(el, rows[0].parts.map(function (p) { return { label: p.label, cls: p.cls }; }));
    tableView(el, [o.first || "Item"].concat(rows[0].parts.map(function (p) { return p.label; })),
      rows.map(function (r) {
        var t = sum(r.parts, "value");
        return [r.label || "All"].concat(r.parts.map(function (p) { return fmt(pct(p.value, t)) + "% (" + p.value + ")"; }));
      }));
  }

  /* ---- columns --------------------------------------------------------- */
  function columns(el, items, o) {
    o = o || {};
    if (!items.some(function (i) { return i.value > 0; })) return empty(el);
    var W = Math.max(260, el.clientWidth), H = 230, bottom = 40, top = 20, left = 34;
    var svg = newSvg(el, W, H);
    var raw = Math.max.apply(null, items.map(function (i) { return i.value; })) || 1;
    var step = niceStep(raw), max = Math.ceil(raw / step) * step;
    var slot = (W - left) / items.length, bw = Math.min(44, slot * 0.58);
    var plotH = H - bottom - top;
    var g = svgEl("g", { "class": "grid" }, svg);
    for (var t = 0; t <= max; t += step) {
      var gy = H - bottom - plotH * t / max;
      svgEl("line", { x1: left, x2: W, y1: gy, y2: gy }, g);
      text(svg, left - 8, gy + 4, fmt(t, 0), "tick", "end");
    }
    svgEl("line", { x1: left, x2: W, y1: H - bottom, y2: H - bottom, "class": "baseline" }, svg);
    var total = sum(items, "value");
    items.forEach(function (it, i) {
      var x0 = left + slot * i, h = plotH * it.value / max, x = x0 + (slot - bw) / 2, y = H - bottom - h;
      var hit = svgEl("rect", { x: x0, y: top, width: slot, height: plotH, "class": "hit" }, svg);
      svgEl("path", { d: vbarPath(x, y, bw, h, 6), "class": "mark fill-" + (it.cls || o.cls || "primary") }, svg);
      text(svg, x + bw / 2, y - 5, fmt(it.value, 0), "lbl-strong", "middle");
      wrapWords(it.short || it.label, Math.max(6, Math.floor(slot / 6.2))).slice(0, 2).forEach(function (line, k) {
        text(svg, x0 + slot / 2, H - bottom + 16 + k * 13, line, "tick-strong", "middle");
      });
      hover(hit, "<strong>" + esc(it.label) + "</strong>" + fmt(it.value, 0) + " (" + fmt(pct(it.value, total)) + "%)");
    });
    tableView(el, ["Answer", "Responses", "%"], items.map(function (i) { return [i.label, i.value, fmt(pct(i.value, total)) + "%"]; }));
  }

  /* ---- donut ----------------------------------------------------------- */
  function donut(el, slices) {
    var total = sum(slices, "value");
    if (!total) return empty(el);
    var S = 200, R = 90, r = 58, cx = S / 2, cy = S / 2;
    el.innerHTML = "";
    var wrap = document.createElement("div");
    wrap.style.cssText = "display:flex;flex-wrap:wrap;align-items:center;gap:16px";
    el.appendChild(wrap);
    var box = document.createElement("div");
    box.style.cssText = "flex:0 0 auto;width:min(200px,100%)";
    wrap.appendChild(box);
    var svg = svgEl("svg", { viewBox: "0 0 " + S + " " + S, role: "img" }, box);
    svgEl("circle", { cx: cx, cy: cy, r: (R + r) / 2, fill: "none", "stroke-width": R - r, "class": "track-ring" }, svg);
    var a0 = -Math.PI / 2, gap = slices.filter(function (s) { return s.value; }).length > 1 ? 0.025 : 0;
    slices.forEach(function (s) {
      if (!s.value) return;
      var a1 = a0 + 2 * Math.PI * s.value / total;
      var s0 = a0 + gap / 2, s1 = a1 - gap / 2;
      var large = s1 - s0 > Math.PI ? 1 : 0;
      var d;
      if (s.value === total) {
        d = "M" + cx + "," + (cy - R) + "A" + R + "," + R + " 0 1 1 " + (cx - 0.01) + "," + (cy - R) + "Z" +
            "M" + cx + "," + (cy - r) + "A" + r + "," + r + " 0 1 0 " + (cx + 0.01) + "," + (cy - r) + "Z";
      } else {
        d = "M" + (cx + R * Math.cos(s0)) + "," + (cy + R * Math.sin(s0)) +
          "A" + R + "," + R + " 0 " + large + " 1 " + (cx + R * Math.cos(s1)) + "," + (cy + R * Math.sin(s1)) +
          "L" + (cx + r * Math.cos(s1)) + "," + (cy + r * Math.sin(s1)) +
          "A" + r + "," + r + " 0 " + large + " 0 " + (cx + r * Math.cos(s0)) + "," + (cy + r * Math.sin(s0)) + "Z";
      }
      var p = svgEl("path", { d: d, "class": "mark fill-" + s.cls, "fill-rule": "evenodd" }, svg);
      hover(p, "<strong>" + esc(s.label) + "</strong>" + fmt(pct(s.value, total)) + "% (" + fmt(s.value, 0) + ")");
      a0 = a1;
    });
    text(svg, cx, cy + 2, fmt(total, 0), "lbl-strong", "middle").setAttribute("style", "font-size:22px;font-weight:700");
    text(svg, cx, cy + 20, "responses", "lbl", "middle");
    var ul = document.createElement("ul");
    ul.className = "legend stacked";
    slices.forEach(function (s) {
      var li = document.createElement("li");
      li.innerHTML = '<svg width="10" height="10" aria-hidden="true"><rect width="10" height="10" rx="2" class="fill-' + s.cls + '"></rect></svg>' +
        '<span class="name">' + esc(s.label) + "</span><strong>" + Math.round(pct(s.value, total)) + "%</strong>";
      ul.appendChild(li);
    });
    wrap.appendChild(ul);
    tableView(el, ["Answer", "Responses", "%"], slices.map(function (s) { return [s.label, s.value, fmt(pct(s.value, total)) + "%"]; }));
  }

  /* ---- line: running total with crosshair ------------------------------ */
  function line(el, points) {
    if (!points.length) return empty(el);
    var W = Math.max(280, el.clientWidth), H = 240, left = 40, bottom = 24, top = 16, right = 16;
    var svg = newSvg(el, W, H);
    var max = Math.max.apply(null, points.map(function (p) { return p.total; })) || 1;
    var step = Math.pow(10, Math.floor(Math.log10(max)));
    var nice = Math.ceil(max / step) * step;
    if (nice / step < 4) step /= 2;
    var plotW = W - left - right, plotH = H - top - bottom;
    function X(i) { return left + (points.length === 1 ? plotW / 2 : plotW * i / (points.length - 1)); }
    function Y(v) { return top + plotH - plotH * v / nice; }
    var g = svgEl("g", { "class": "grid" }, svg);
    for (var t = 0; t <= nice + 0.001; t += step) {
      svgEl("line", { x1: left, x2: W - right, y1: Y(t), y2: Y(t) }, g);
      text(svg, left - 6, Y(t) + 4, fmt(t, 0), "tick", "end");
    }
    var every = Math.max(1, Math.ceil(points.length / Math.floor(plotW / 70)));
    points.forEach(function (p, i) {
      if (i % every === 0 || i === points.length - 1) {
        var d = new Date(p.date + "T00:00:00");
        text(svg, X(i), H - 6, d.toLocaleDateString("en-GB", { day: "numeric", month: "short" }), "tick", "middle");
      }
    });
    var area = "M" + X(0) + "," + Y(0);
    var path = "";
    points.forEach(function (p, i) { path += (i ? "L" : "M") + X(i) + "," + Y(p.total); area += "L" + X(i) + "," + Y(p.total); });
    area += "L" + X(points.length - 1) + "," + Y(0) + "Z";
    svgEl("path", { d: area, fill: "#11375E", "fill-opacity": 0.08 }, svg);
    svgEl("path", { d: path, fill: "none", stroke: "#11375E", "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" }, svg);
    if (points.length <= 45) points.forEach(function (p, i) {
      svgEl("circle", { cx: X(i), cy: Y(p.total), r: 3.5, fill: "#11375E", stroke: "#fff", "stroke-width": 1.5 }, svg);
    });
    var last = points[points.length - 1];
    svgEl("circle", { cx: X(points.length - 1), cy: Y(last.total), r: 4, fill: "#11375E", stroke: "#fff", "stroke-width": 2 }, svg);
    text(svg, X(points.length - 1) - 8, Y(last.total) - 8, fmt(last.total, 0), "lbl-strong", "end");
    var cross = svgEl("line", { y1: top, y2: top + plotH, stroke: "#94A3B8", "stroke-width": 1, visibility: "hidden" }, svg);
    var dot = svgEl("circle", { r: 4, fill: "#11375E", stroke: "#fff", "stroke-width": 2, visibility: "hidden" }, svg);
    var hit = svgEl("rect", { x: left, y: top, width: plotW, height: plotH, "class": "hit" }, svg);
    hit.addEventListener("mousemove", function (e) {
      var box = svg.getBoundingClientRect();
      var px = (e.clientX - box.left) * W / box.width;
      var i = Math.round((px - left) / plotW * (points.length - 1));
      i = Math.max(0, Math.min(points.length - 1, i));
      var p = points[i];
      cross.setAttribute("x1", X(i)); cross.setAttribute("x2", X(i)); cross.setAttribute("visibility", "visible");
      dot.setAttribute("cx", X(i)); dot.setAttribute("cy", Y(p.total)); dot.setAttribute("visibility", "visible");
      var d = new Date(p.date + "T00:00:00");
      showTip(e, "<strong>" + d.toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" }) +
        "</strong>" + fmt(p.value, 0) + " that day · " + fmt(p.total, 0) + " in total");
    });
    hit.addEventListener("mouseleave", function () { hideTip(); cross.setAttribute("visibility", "hidden"); dot.setAttribute("visibility", "hidden"); });
    tableView(el, ["Date", "That day", "Running total"], points.map(function (p) { return [p.date, p.value, p.total]; }));
  }

  /* ---- map: depot bubbles on Zimbabwe, with a Greater Harare inset ------ */
  function map(el, m, depots) {
    var W = Math.max(300, el.clientWidth);
    var wide = W >= 560;
    var lons = m.outline.map(function (p) { return p[0]; }), lats = m.outline.map(function (p) { return p[1]; });
    var minLon = Math.min.apply(null, lons), maxLon = Math.max.apply(null, lons);
    var minLat = Math.min.apply(null, lats), maxLat = Math.max.apply(null, lats);
    var k = Math.cos((minLat + maxLat) / 2 * Math.PI / 180);
    var mainW = wide ? W * 0.68 : W, pad = 10;
    var scale = (mainW - 2 * pad) / ((maxLon - minLon) * k);
    var mainH = (maxLat - minLat) * scale + 2 * pad;
    var insetW = wide ? W - mainW - 16 : W, insetH = wide ? Math.min(mainH, insetW * 0.95) : W * 0.7;
    var H = wide ? mainH : mainH + insetH + 28;
    var svg = newSvg(el, W, H);
    function P(lon, lat) { return [pad + (lon - minLon) * k * scale, pad + (maxLat - lat) * scale]; }
    var d = m.outline.map(function (p, i) { var q = P(p[0], p[1]); return (i ? "L" : "M") + q[0].toFixed(1) + "," + q[1].toFixed(1); }).join("") + "Z";
    svgEl("path", { d: d, "class": "land" }, svg);

    var maxN = Math.max.apply(null, depots.map(function (x) { return x.n; })) || 1;
    function radius(n, big) { return n ? Math.max(3.5, Math.sqrt(n / maxN) * (big ? 11 : 12)) : 3; }
    function tipFor(x) {
      return "<strong>" + esc(x.name) + "</strong>" + esc(x.region) + "<br>Customer index: " + fmt(x.value) +
        (x.value != null ? " (" + esc(bandLabel(x.value)) + ")" : "") + "<br>Responses: " + x.n +
        (x.small ? " (under " + DATA.quality.min_sample + ")" : "") + (x.pct_satisfied != null ? "<br>Satisfied overall: " + fmt(x.pct_satisfied, 0) + "%" : "");
    }
    function bubble(parent, cx, cy, x, big) {
      var cls = "bubble mark " + (x.value == null ? "none" : "fill-" + bandCls(x.value)) + (x.small ? " small" : "");
      var c = svgEl("circle", { cx: cx, cy: cy, r: radius(x.n, big), "class": cls }, parent);
      hover(c, tipFor(x));
      return c;
    }
    var hb = m.harare_box;
    var harare = depots.filter(function (x) { return x.region === "Harare Region"; });
    var others = depots.filter(function (x) { return x.region !== "Harare Region"; });
    // Largest first so small circles stay on top.
    others.slice().sort(function (a, b) { return b.n - a.n; }).forEach(function (x) {
      var q = P(x.lon, x.lat); bubble(svg, q[0], q[1], x, false);
    });
    var b0 = P(hb.lon[0], hb.lat[1]), b1 = P(hb.lon[1], hb.lat[0]);
    svgEl("rect", { x: b0[0], y: b0[1], width: b1[0] - b0[0], height: b1[1] - b0[1], "class": "inset-box" }, svg);
    [["Bulawayo", 28.58, -20.15], ["Mutare", 32.67, -18.97], ["Masvingo", 30.83, -20.07], ["Gweru", 29.82, -19.45], ["Hwange", 26.5, -18.36]].forEach(function (t) {
      var q = P(t[1], t[2]), nearEdge = q[0] > mainW - 50;
      text(svg, q[0] + (nearEdge ? -9 : 9), q[1] + 3, t[0], "town", nearEdge ? "end" : "start");
    });

    // Inset
    var ix = wide ? mainW + 16 : 0, iy = wide ? 0 : mainH + 28;
    svgEl("rect", { x: ix, y: iy, width: insetW, height: insetH, rx: 8, "class": "inset-frame" }, svg);
    text(svg, ix + 10, iy + 18, "Greater Harare", "lbl-strong");
    var ik = Math.min((insetW - 30) / ((hb.lon[1] - hb.lon[0]) * k), (insetH - 40) / (hb.lat[1] - hb.lat[0]));
    function IP(lon, lat) { return [ix + 15 + (lon - hb.lon[0]) * k * ik, iy + 28 + (hb.lat[1] - lat) * ik]; }
    if (wide) svgEl("path", { d: "M" + b1[0] + "," + b0[1] + "L" + ix + "," + (iy + 10), "class": "leader" }, svg);
    harare.slice().sort(function (a, b) { return b.n - a.n; }).forEach(function (x) {
      var q = IP(x.lon, x.lat);
      bubble(svg, q[0], q[1], x, true);
      text(svg, q[0], q[1] + radius(x.n, true) + 11, x.name, "town", "middle");
    });

    var leg = DATA.bands.map(function (b) { return { label: b.range + " " + b.label, cls: b.cls }; });
    leg.push({ label: "No responses", cls: "muted" });
    legend(el, leg);
    tableView(el, ["Depot", "Region", "Responses", "Customer index"], depots.map(function (x) {
      return [x.name, x.region, x.n, fmt(x.value)];
    }));
  }

  /* ---- wire up each chart ---------------------------------------------- */
  var CAT = ["c1", "c2", "c3", "c4"];
  function opts(o) { return o.items.map(function (i) { return { label: i.label, value: i.value, pct: i.pct, key: i.key }; }); }
  function scoreRow(r) { return { label: r.label, value: r.value, n: r.n, moe: r.moe, dot: bandCls(r.value) }; }
  var scoreTip = function (r) {
    return fmt(r.value) + " / 100 · " + esc(bandLabel(r.value)) +
      (r.moe != null ? "<br>±" + fmt(r.moe) + " (95% margin of error)" : "") +
      (r.n != null ? "<br>" + r.n + " respondents" : "");
  };
  var scoreHead = ["Item", "Score (0–100)", "Respondents"];
  var scoreExtra = function (r) { return [r.n == null ? "" : r.n]; };
  var moeHead = ["Item", "Score (0–100)", "± 95%", "Respondents"];
  var moeExtra = function (r) { return [r.moe == null ? "–" : "±" + fmt(r.moe), r.n == null ? "" : r.n]; };

  var charts = {
    timeline: function (el) { line(el, DATA.timeline); },
    segments: function (el) {
      donut(el, DATA.segments.map(function (s, i) { return { label: s.label, value: s.value, cls: CAT[i] }; }));
    },
    compare: function (el) {
      pairs(el, DATA.dimensions.map(function (d) {
        return { label: d.key + " " + d.label, domestic: d.by_segment.domestic, business: d.by_segment.business };
      }), [{ key: "domestic", label: "Domestic customers", cls: "c1" }, { key: "business", label: "Business customers", cls: "c2" }]);
    },
    dimensions: function (el) {
      hbars(el, DATA.dimensions.map(function (d) {
        return { label: d.key + " " + d.label, sub: d.weight + "%", value: d.value, n: d.n, moe: d.moe, dot: bandCls(d.value) };
      }), { max: 100, tip: scoreTip, head: moeHead, extra: moeExtra });
    },
    importance: function (el) {
      var rows = DATA.importance.map(function (d) { return { label: d.key + " " + d.label, set: d.set, derived: d.derived }; });
      var top = Math.max.apply(null, rows.map(function (r) { return Math.max(r.set || 0, r.derived || 0); }));
      pairs(el, rows, [{ key: "set", label: "Set weight %", cls: "c1" }, { key: "derived", label: "Suggested by B9.1 %", cls: "c2" }],
        { max: Math.max(25, Math.ceil(top / 5) * 5) });
    },
    "dimension-dist": function (el) {
      stacks(el, DATA.dimensions.map(function (d) { return { label: d.key + " " + d.label, parts: d.parts }; }), { first: "Dimension" });
    },
    classes: function (el) {
      hbars(el, DATA.classes.map(function (c) { return { label: c.label, value: c.value, n: c.n, moe: c.moe, dot: bandCls(c.value) }; }),
        { max: 100, tip: scoreTip, head: moeHead, extra: moeExtra });
    },
    b91: function (el) { stacks(el, [{ label: "", parts: DATA.overall.b91 }], { first: "Answer" }); },
    b93: function (el) {
      stacks(el, [{ label: "", parts: DATA.overall.b93.map(function (i) { return { label: i.label, value: i.value, cls: i.cls }; }) }], { first: "Answer" });
    },
    b92: function (el) { stacks(el, [{ label: "", parts: DATA.overall.b92 }], { first: "Answer" }); },
    map: function (el) { map(el, DATA.map, DATA.depots); },
    regions: function (el) {
      hbars(el, DATA.regions.map(function (g) { return { label: g.label, value: g.value, n: g.n, moe: g.moe, dot: bandCls(g.value) }; }),
        { max: 100, tip: scoreTip, head: ["Region", "Score (0–100)", "± 95%", "Responses"], extra: moeExtra });
    },
    nps: function (el) {
      var h = DATA.headline, rows = [];
      if (h.nps_customers) rows.push({ label: "Customers (B9.4)", parts: h.nps_customers.parts, score: h.nps_customers.score, n: h.nps_customers.n });
      if (h.nps_stakeholders) rows.push({ label: "Other stakeholders (D11)", parts: h.nps_stakeholders.parts, score: h.nps_stakeholders.score, n: h.nps_stakeholders.n });
      stacks(el, rows, { first: "Group", label: true, score: function (r) { return "NPS " + (r.score > 0 ? "+" : "") + r.score + " · " + r.n + " answers"; } });
    },
    "c-items": function (el) {
      hbars(el, DATA.business.items.map(scoreRow), { max: 100, tip: scoreTip, head: scoreHead, extra: scoreExtra });
    },
    c6: function (el) {
      var short = { lt100: "< $100", "100-500": "$100–500", "501-2000": "$501–2k", gt2000: "> $2k", pnts: "Not said" };
      columns(el, opts(DATA.business.c6).map(function (i) { return { label: i.label, value: i.value, short: short[i.key] }; }));
    },
    c7: function (el) {
      donut(el, opts(DATA.business.c7).map(function (i, n) { return { label: i.label, value: i.value, cls: CAT[n] }; }));
    },
    "d-items": function (el) {
      hbars(el, DATA.stakeholders.items.map(scoreRow), { max: 100, tip: scoreTip, head: scoreHead, extra: scoreExtra });
    },
    "d-types": function (el) {
      hbars(el, DATA.stakeholders.types, { digits: 0, head: ["Type", "Responses"] });
    },
    e3: function (el) {
      var rows = opts(DATA.views.e3).sort(function (a, b) { return b.value - a.value; });
      hbars(el, rows.map(function (r) { return { label: r.label, value: r.pct, n: r.value }; }),
        { suffix: "%", digits: 0, head: ["Priority", "% of respondents", "Responses"], extra: function (r) { return [r.n]; },
          tip: function (r) { return fmt(r.value, 0) + "% · " + r.n + " respondents"; } });
    },
    e6: function (el) {
      var rows = opts(DATA.views.e6).sort(function (a, b) { return b.value - a.value; });
      hbars(el, rows.map(function (r) { return { label: r.label, value: r.pct, n: r.value }; }),
        { suffix: "%", digits: 0, head: ["Channel", "% of respondents", "Responses"], extra: function (r) { return [r.n]; },
          tip: function (r) { return fmt(r.value, 0) + "% · " + r.n + " respondents"; } });
    },
    e4: function (el) {
      var cls = { clearly: "s5", somewhat: "s3", no: "s1" };
      donut(el, opts(DATA.views.e4).map(function (i) { return { label: i.label, value: i.value, cls: cls[i.key] }; }));
    },
    e5: function (el) {
      hbars(el, DATA.views.e5.items.map(function (i) {
        return { label: i.label + (i.correct ? " (correct)" : ""), value: i.pct, n: i.value, cls: i.correct ? "s5" : "muted" };
      }), { suffix: "%", digits: 0, head: ["Answer", "% of respondents", "Responses"], extra: function (r) { return [r.n]; },
        tip: function (r) { return fmt(r.value, 0) + "% · " + r.n + " respondents"; } });
    },
    age: function (el) {
      columns(el, opts(DATA.profile.age).filter(function (i) { return i.key !== "under18"; }).map(function (i) {
        return { label: i.label, value: i.value, short: i.key === "pnts" ? "Not said" : i.label };
      }));
    },
    types: function (el) {
      hbars(el, opts(DATA.profile.types), { digits: 0, head: ["Answer", "Responses"] });
    },
    sample: function (el) {
      var target = DATA.quality.min_sample;
      hbars(el, DATA.quality.segments.map(function (s) {
        return { label: s.label + (s.key === "domestic" ? " (aim for " + DATA.quality.domestic_target + ")" : ""), value: s.value, cls: s.short ? "s2" : "primary" };
      }), { digits: 0, ref: { value: target, label: "Minimum " + target }, head: ["Respondent type", "Responses"],
        tip: function (r) { return fmt(r.value, 0) + " responses" + (r.value < target ? "<br>Below the minimum of " + target : ""); } });
    }
  };

  function drawAll() {
    hideTip();
    document.querySelectorAll("[data-ring]").forEach(ring);
    document.querySelectorAll("[data-chart]").forEach(function (el) {
      var fn = charts[el.getAttribute("data-chart")];
      if (fn) { try { fn(el); } catch (err) { empty(el, "This chart could not be drawn."); if (window.console) console.error(err); } }
    });
  }
  drawAll();
  var lastW = window.innerWidth, timer;
  window.addEventListener("resize", function () {
    if (window.innerWidth === lastW) return;
    lastW = window.innerWidth;
    clearTimeout(timer);
    timer = setTimeout(drawAll, 150);
  });
})();
