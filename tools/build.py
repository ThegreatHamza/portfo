#!/usr/bin/env python3
"""Build the portfolio pages and both CVs from data/profile.json.

Usage:  python3 tools/build.py            (pages + PDFs)
        python3 tools/build.py --no-pdf   (pages only)

Writes:
  index.html            English page (default)
  fr/index.html         French page
  cv/Hamza-Mohamed-Mahamoud-CV-Dev-EN.pdf, cv/Hamza-Mohamed-Mahamoud-CV-Dev-FR.pdf  (A4, one page)
  Hamza-Mohamed-Mahamoud-CV.pdf   copy of the English CV (old link kept working)
Needs Google Chrome or Chromium for the PDFs.
"""
import html, json, pathlib, shutil, subprocess, sys, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "data" / "profile.json").read_text(encoding="utf-8"))
E = html.escape
SITE = "https://" + D["site"]


def L(o, lang):
    return o[lang] if isinstance(o, dict) else o


UI = {
    "en": dict(
        title="Hamza Mohamed Mahamoud, web developer, AI agents and automation expert",
        desc="Web apps, AI agents and automations built and deployed by Hamza Mohamed Mahamoud in Djibouti: Supabase, Vercel, Claude Code, Make.com and n8n.",
        skip="Skip to content", menu="Menu", here="EN", other="FR", other_name="Français",
        nav=[("work", "Work"), ("agents", "Agents"), ("about", "About"), ("contact", "Contact")],
        cv="Download CV (PDF)", wa="Message on WhatsApp", who_sub="Djibouti, UTC+3",
        avail="Available for freelance projects, remote roles and jobs in Djibouti",
        run_title="Example run", run_name="Telegram admin assistant", run_done="Done",
        run_msg="Draft the quote for the 3-bedroom villa job and email it to the client.",
        run_steps=[("Telegram", "Request received"), ("AI model on OpenRouter", "Reads the task: quote, then email"),
                   ("Google Docs", "Quote written from the price list"), ("Gmail", "Sent to the client with the PDF")],
        run_back="Done. The quote is in your Drive and the client has it in their inbox.",
        run_foot="One of my Make.com scenarios. The steps are real; the request is an example.",
        s_services="What I can do for you", s_services_p="Three kinds of work, often combined in one project: the app your customers use, the AI that does the thinking, and the automations that move the data.",
        s_work="Selected work", s_work_p="Products I designed, built and deployed myself. Each one is live or has its code on GitHub.",
        open="Open the app", code="View the code", problem="Problem", built="What I built", details="Details", demo="Shown with demo data.",
        more="More projects", s_agents="AI agents and automations",
        s_agents_p="My own business runs on the same tools I sell. An orchestrator reads each request and hands it to the right specialist; nothing is sent, published or invoiced without my approval.",
        team="My Claude Code team", orch="orchestrator", orch_t="Reads every request, routes it to a specialist and checks the result",
        autos="Automations", repo="See the agents repository",
        s_about="About me", portrait="Hamza Mohamed Mahamoud in Djibouti",
        civil="I am also a civil engineer. My engineering portfolio and CV:",
        training="Training", skills="Core stack", languages="Languages", education="Degrees",
        s_contact="Contact", big="Tell me what you need: an app, an AI assistant or an automation.",
        c_email="Email", c_phone="Phone and WhatsApp", c_gh="GitHub", c_cv="CV", c_loc="Location",
        cv_en="English (PDF)", cv_fr="Français (PDF)", foot="Built by hand and hosted on Vercel.", updated="Updated December 2026",
        cvL=dict(exp="Experience", edu="Education", training="Training", skills="Skills", langs="Languages", projects="Selected projects",
                 contact="Contact", portfolio="Portfolio", civil="Engineering portfolio"),
    ),
    "fr": dict(
        title="Hamza Mohamed Mahamoud, développeur web, expert en agents IA et automatisation",
        desc="Applications web, agents IA et automatisations conçus et mis en ligne par Hamza Mohamed Mahamoud à Djibouti : Supabase, Vercel, Claude Code, Make.com et n8n.",
        skip="Aller au contenu", menu="Menu", here="FR", other="EN", other_name="English",
        nav=[("work", "Réalisations"), ("agents", "Agents"), ("about", "Parcours"), ("contact", "Contact")],
        cv="Télécharger le CV (PDF)", wa="Écrire sur WhatsApp", who_sub="Djibouti, UTC+3",
        avail="Disponible pour des missions freelance, des postes à distance et des emplois à Djibouti",
        run_title="Exemple d'exécution", run_name="Assistant administratif Telegram", run_done="Terminé",
        run_msg="Prépare le devis du chantier de la villa F4 et envoie-le au client par e-mail.",
        run_steps=[("Telegram", "Demande reçue"), ("Modèle d'IA sur OpenRouter", "Comprend la tâche : devis, puis e-mail"),
                   ("Google Docs", "Devis rédigé à partir du bordereau de prix"), ("Gmail", "Envoyé au client avec le PDF")],
        run_back="C'est fait. Le devis est dans ton Drive et le client l'a reçu.",
        run_foot="Un de mes scénarios Make.com. Les étapes sont réelles ; la demande est un exemple.",
        s_services="Ce que je peux faire pour vous", s_services_p="Trois types de travail, souvent réunis dans un même projet : l'application que vos clients utilisent, l'IA qui réfléchit et les automatisations qui font circuler les données.",
        s_work="Réalisations", s_work_p="Des produits que j'ai conçus, développés et mis en ligne moi-même. Chacun est en ligne ou son code est sur GitHub.",
        open="Ouvrir l'application", code="Voir le code", problem="Le problème", built="Ce que j'ai construit", details="Détails", demo="Captures avec des données de démonstration.",
        more="Autres projets", s_agents="Agents IA et automatisations",
        s_agents_p="Mon activité tourne sur les outils que je vends. Un orchestrateur lit chaque demande et la confie au bon spécialiste ; rien n'est envoyé, publié ou facturé sans mon accord.",
        team="Mon équipe Claude Code", orch="orchestrateur", orch_t="Lit chaque demande, la confie à un spécialiste et vérifie le résultat",
        autos="Automatisations", repo="Voir le dépôt des agents",
        s_about="Parcours", portrait="Hamza Mohamed Mahamoud à Djibouti",
        civil="Je suis aussi ingénieur en génie civil. Mon portfolio et mon CV d'ingénieur :",
        training="Formations", skills="Compétences techniques", languages="Langues", education="Diplômes",
        s_contact="Contact", big="Dites-moi ce dont vous avez besoin : une application, un assistant IA ou une automatisation.",
        c_email="E-mail", c_phone="Téléphone et WhatsApp", c_gh="GitHub", c_cv="CV", c_loc="Lieu",
        cv_en="English (PDF)", cv_fr="Français (PDF)", foot="Fait main et hébergé sur Vercel.", updated="Mis à jour en décembre 2026",
        cvL=dict(exp="Expérience", edu="Formation", training="Formations en ligne", skills="Compétences", langs="Langues", projects="Projets choisis",
                 contact="Contact", portfolio="Portfolio", civil="Portfolio ingénieur"),
    ),
}

APP = {  # 20x20 line icons for the run
    "Telegram": '<path d="M3 10.5 17 4l-2.5 13-4.5-3.5-2.5 2.5v-4L15 6"/>',
    "AI": '<rect x="4" y="4" width="12" height="12" rx="3"/><path d="M8 8h4v4H8zM10 2v2M10 16v2M2 10h2M16 10h2"/>',
    "Google Docs": '<path d="M5 2h7l4 4v12H5zM12 2v4h4M8 10h6M8 13h6"/>',
    "Gmail": '<rect x="2.5" y="4.5" width="15" height="11" rx="1.5"/><path d="M3 5.5l7 5.5 7-5.5"/>',
}
ICO = {
    "pdf": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg>',
    "wa": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M4 20l1.3-4A8 8 0 1 1 8 18.7z"/><path d="M9 9.5c0 3 2.5 5.5 5.5 5.5l1-1.5-2-1-1 .8a4 4 0 0 1-1.8-1.8l.8-1-1-2z"/></svg>',
}


def chips(items):
    return '<ul class="stack">' + "".join(f"<li>{E(x)}</li>" for x in items) + "</ul>"


def page(lang):
    T = UI[lang]
    pre = "" if lang == "en" else "../"
    url = SITE + ("/" if lang == "en" else "/fr/")
    other_href = "fr/" if lang == "en" else "../"
    cv_here = f"{pre}cv/Hamza-Mohamed-Mahamoud-CV-Dev-{lang.upper()}.pdf"
    wa_txt = ("Hello Hamza, I found your portfolio and would like to talk about a project." if lang == "en"
              else "Bonjour Hamza, j'ai vu votre portfolio et j'aimerais parler d'un projet.")
    wa = D["whatsapp"] + "?text=" + urllib.parse.quote(wa_txt)

    icons = [APP["Telegram"], APP["AI"], APP["Google Docs"], APP["Gmail"]]
    steps = "".join(f'<li><span class="app"><svg viewBox="0 0 20 20" aria-hidden="true">{icons[i]}</svg></span>'
                    f'<div><b>{E(a)}</b><span>{E(b)}</span></div></li>' for i, (a, b) in enumerate(T["run_steps"]))
    facts = "".join(f'<li><b>{E(f["value"])}</b><span>{E(L(f["label"], lang))}</span></li>' for f in D["facts"])
    services = "".join(f'<div class="service"><h3>{E(L(s["title"], lang))}</h3><p>{E(L(s["text"], lang))}</p>'
                       f'<ul>{"".join(f"<li>{E(i)}</li>" for i in L(s["items"], lang))}</ul></div>' for s in D["services"])
    F = D["feature"]
    shots = "".join(f'<img src="{pre}{i["src"]}" width="1600" height="1000" alt="{E(L(i["alt"], lang))}" loading="lazy">' for i in F["images"])
    work = []
    for w in D["work"]:
        links = [f'<a href="{w["url"]}" rel="noopener">{T["open"]}</a>']
        if w.get("code"):
            links.append(f'<a href="{w["code"]}" rel="noopener">{T["code"]}</a>')
        pos = ' class="phone"' if w.get("tall") else ""
        work.append(f'<article class="item"><div class="pic"><img src="{pre}{w["img"]}" alt="{E(w["name"])}" loading="lazy"{pos}></div>'
                    f'<span class="kind">{E(L(w["kind"], lang))}</span><h3>{E(w["name"])}</h3><p>{E(L(w["text"], lang))}</p>'
                    f'{chips(w["stack"])}<div class="links">{"".join(links)}</div></article>')
    more = "".join(
        f'<li><b>{f"<a href={chr(34)}{m["url"]}{chr(34)} rel=noopener>" if m["url"] else ""}{E(m.get("nameFr", m["name"]) if lang == "fr" else m["name"])}{"</a>" if m["url"] else ""}</b>'
        f'<span>{E(L(m["text"], lang))}</span><em>{E(m["stack"])}</em></li>' for m in D["more"])
    team = (f'<li class="orch"><b>CLAUDE.md ({T["orch"]})</b><span>{E(T["orch_t"])}</span></li>' +
            "".join(f'<li><b>{E(a["name"])}</b><span>{E(L(a["text"], lang))}</span></li>' for a in D["agents"]))
    autos = "".join(f'<li><h3>{E(L(a["title"], lang))}</h3><p>{E(L(a["text"], lang))}</p><small>{E(a["stack"])}</small></li>' for a in D["automations"])
    jobs = "".join(f'<li><div class="when">{E(L(j["when"], lang))}</div><div><h3>{E(L(j["role"], lang))}</h3><p class="org">{E(L(j["org"], lang))}</p>'
                   f'<ul>{"".join(f"<li>{E(p)}</li>" for p in L(j["points"], lang))}</ul></div></li>' for j in D["experience"])
    training = "".join(f'<li>{E(t["name"])}<small>{E(L(t["detail"], lang))}</small></li>' for t in D["training"])
    skills = "".join(f'<dt>{E(L(s["group"], lang))}</dt><dd>{E(L(s["items"], lang))}</dd>' for s in D["skills"])
    langs = "".join(f'<li>{E(L(l["name"], lang))}<span>{E(L(l["level"], lang))}</span></li>' for l in D["languages"])
    degs = "".join(f'<li>{E(L(e["title"], lang))}<small>{E(L(e["school"], lang))}, {E(e["years"])}</small></li>' for e in D["education"])
    nav = "".join(f'<a href="#{i}">{E(t)}</a>' for i, t in T["nav"])
    ld = {"@context": "https://schema.org", "@type": "Person", "name": D["name"], "jobTitle": L(D["title"], lang), "url": url,
          "email": "mailto:" + D["email"], "telephone": D["phoneHref"], "image": SITE + "/img/hamza-portrait.webp",
          "address": {"@type": "PostalAddress", "addressCountry": "DJ"}, "sameAs": [D["github"], D["civilSite"]],
          "knowsAbout": ["React", "Next.js", "TypeScript", "Supabase", "Claude Code", "AI agents", "Make.com", "n8n"]}

    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(T["title"])}</title>
<meta name="description" content="{E(T["desc"])}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{SITE}/"><link rel="alternate" hreflang="fr" href="{SITE}/fr/"><link rel="alternate" hreflang="x-default" href="{SITE}/">
<meta property="og:type" content="profile"><meta property="og:title" content="{E(T["title"])}"><meta property="og:description" content="{E(T["desc"])}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/img/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#f3f6f8">
<link rel="icon" href="{pre}favicon.svg" type="image/svg+xml">
<link rel="preload" href="{pre}fonts/bricolage-grotesque-latin-standard-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{pre}styles.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#main">{T["skip"]}</a>
<header class="top"><div class="wrap">
  <a class="brand" href="#top"><img src="{pre}img/hamza-portrait.webp" alt="" width="34" height="34"><span>{E(" ".join(D["name"].split()[:2]))}<span class="last"> {E(D["name"].split()[-1])}</span></span></a>
  <button class="menu" aria-expanded="false" aria-controls="nav">{T["menu"]}</button>
  <nav class="nav" id="nav" aria-label="Navigation">{nav}</nav>
  <div class="lang"><span aria-current="true">{T["here"]}</span><a href="{other_href}" lang="{T["other"].lower()}" hreflang="{T["other"].lower()}" title="{T["other_name"]}">{T["other"]}</a></div>
</div></header>
<main id="main">
<section class="hero" id="top"><div class="wrap">
  <div>
    <p class="who"><img src="{pre}img/hamza-portrait.webp" alt="" width="52" height="52"><span>{E(D["name"])}<small>{E(L(D["title"], lang))}</small></span></p>
    <h1>{E(L(D["headline"], lang))}</h1>
    <p class="lede">{E(L(D["lede"], lang))}</p>
    <div class="actions">
      <a class="btn solid" href="{cv_here}" download>{ICO["pdf"]}{T["cv"]}</a>
      <a class="btn line" href="{wa}" rel="noopener">{ICO["wa"]}{T["wa"]}</a>
    </div>
    <p class="avail"><span class="dot"></span>{T["avail"]}</p>
  </div>
  <figure class="run" aria-label="{E(T["run_name"])}" style="margin:0">
    <div class="run-head"><span>{T["run_title"]}: <b>{E(T["run_name"])}</b></span><span class="run-status"><span class="dot"></span>{T["run_done"]}</span></div>
    <p class="msg out"><small>Hamza, Telegram</small>{E(T["run_msg"])}</p>
    <ol class="steps">{steps}</ol>
    <p class="msg back"><small>Bot</small>{E(T["run_back"])}</p>
    <figcaption class="run-foot">{E(T["run_foot"])}</figcaption>
  </figure>
</div></section>
<div class="facts"><ul class="wrap">{facts}</ul></div>

<section class="sec" id="services" aria-labelledby="s-t"><div class="wrap">
  <div class="sec-head"><h2 id="s-t">{T["s_services"]}</h2><p>{T["s_services_p"]}</p></div>
  <div class="services">{services}</div>
</div></section>

<section class="sec" id="work" aria-labelledby="w-t" style="padding-top:0"><div class="wrap">
  <div class="sec-head"><h2 id="w-t">{T["s_work"]}</h2><p>{T["s_work_p"]}</p></div>
  <article class="feature">
    <div class="shots">{shots}</div>
    <div>
      <span class="kind">{E(L(F["kind"], lang))}</span>
      <h3>{E(F["name"])}</h3>
      <p class="pitch">{E(L(F["pitch"], lang))}</p>
      <dl><dt>{T["problem"]}</dt><dd>{E(L(F["problem"], lang))}</dd><dt>{T["built"]}</dt><dd>{E(L(F["built"], lang))}</dd><dt>{T["details"]}</dt><dd>{E(L(F["details"], lang))} {T["demo"]}</dd></dl>
      {chips(F["stack"])}
      <div class="links"><a href="{F["url"]}" rel="noopener">{T["open"]}</a><a href="{F["code"]}" rel="noopener">{T["code"]}</a></div>
    </div>
  </article>
  <div class="work">{"".join(work)}</div>
  <div class="more"><h3>{T["more"]}</h3><ul>{more}</ul></div>
</div></section>

<section class="sec dark" id="agents" aria-labelledby="a-t"><div class="wrap">
  <div class="sec-head"><h2 id="a-t">{T["s_agents"]}</h2><p>{T["s_agents_p"]}</p></div>
  <div class="agents">
    <div><h4>{T["team"]}</h4><ul class="team">{team}</ul><div class="links" style="margin-top:1.25rem"><a href="{D["agentsRepo"]}" rel="noopener">{T["repo"]}</a></div></div>
    <div><h4>{T["autos"]}</h4><ul class="autos">{autos}</ul></div>
  </div>
</div></section>

<section class="sec" id="about" aria-labelledby="ab-t"><div class="wrap">
  <div class="sec-head"><h2 id="ab-t">{T["s_about"]}</h2></div>
  <div class="about">
    <figure><img src="{pre}img/hamza-portrait.webp" width="880" height="1100" alt="{E(D["name"])}" loading="lazy"><figcaption>{E(T["portrait"])}</figcaption></figure>
    <div>
      <p class="summary">{E(L(D["summary"], lang))}</p>
      <ul class="jobs">{jobs}</ul>
      <p class="civil">{T["civil"]} <a href="{D["civilSite"]}{"/en/" if lang == "en" else "/"}" rel="noopener">ingenieurhamza.vercel.app</a></p>
    </div>
  </div>
  <div class="cols">
    <div><h3>{T["skills"]}</h3><dl class="sk">{skills}</dl></div>
    <div><h3>{T["training"]}</h3><ul class="plain">{training}</ul></div>
    <div><h3>{T["education"]}</h3><ul class="plain">{degs}</ul><h3 style="margin-top:2rem">{T["languages"]}</h3><ul class="plain lg">{langs}</ul></div>
  </div>
</div></section>

<section class="sec contact" id="contact" aria-labelledby="c-t"><div class="wrap">
  <div class="contact-grid">
    <div><h2 id="c-t" class="big">{E(T["big"])}</h2>
      <div class="actions"><a class="btn solid" href="{wa}" rel="noopener">{ICO["wa"]}{T["wa"]}</a><a class="btn line" href="mailto:{D["email"]}">{E(D["email"])}</a></div></div>
    <ul class="cards">
      <li><small>{T["c_phone"]}</small><a href="tel:{D["phoneHref"]}">{E(D["phone"])}</a></li>
      <li><small>{T["c_email"]}</small><a href="mailto:{D["email"]}">{E(D["email"])}</a></li>
      <li><small>{T["c_gh"]}</small><a href="{D["github"]}" rel="noopener">github.com/ThegreatHamza</a></li>
      <li><small>{T["c_cv"]}</small><span><a href="{pre}cv/Hamza-Mohamed-Mahamoud-CV-Dev-EN.pdf" download>{T["cv_en"]}</a><br><a href="{pre}cv/Hamza-Mohamed-Mahamoud-CV-Dev-FR.pdf" download>{T["cv_fr"]}</a></span></li>
      <li><small>{T["c_loc"]}</small><span>{E(L(D["location"], lang))}</span></li>
    </ul>
  </div>
</div></section>
</main>
<footer class="foot"><div class="wrap"><span>© 2026 {E(D["name"])}. {T["foot"]}</span><span>{T["updated"]}</span></div></footer>
<script src="{pre}script.js" defer></script>
</body>
</html>
"""


def cv_html(lang):
    T = UI[lang]; C = T["cvL"]
    fonts = (ROOT / "fonts").as_uri()
    jobs = "".join(f'<div class="job"><div class="jt"><h3>{E(L(j["role"], lang))}</h3><span>{E(L(j["when"], lang))}</span></div>'
                   f'<p class="org">{E(L(j["org"], lang))}</p><ul>{"".join(f"<li>{E(p)}</li>" for p in L(j["points"], lang))}</ul></div>'
                   for j in D["experience"])
    F = D["feature"]
    projects = [(F["name"], F["url"], L(F["pitch"], lang), ", ".join(F["stack"][:4]))]
    projects += [(w["name"], w["url"], L(w["text"], lang).split(". ")[0].rstrip(".") + ".", ", ".join(w["stack"][:3])) for w in D["work"][:2]]
    proj = "".join(f'<div class="pj"><div class="jt"><h3>{E(n)}</h3><span>{E(u.replace("https://", ""))}</span></div><p>{E(t)} <i>{E(s)}</i></p></div>'
                   for n, u, t, s in projects)
    skills = "".join(f'<p><b>{E(L(s["group"], lang))} :</b> {E(L(s["items"], lang))}</p>' if lang == "fr" else f'<p><b>{E(L(s["group"], lang))}:</b> {E(L(s["items"], lang))}</p>' for s in D["skills"])
    training = "".join(f'<li>{E(t["name"])}<i>{E(L(t["detail"], lang))}</i></li>' for t in D["training"])
    degs = "".join(f'<li>{E(L(e["title"], lang))}<i>{E(L(e["school"], lang))}, {E(e["years"])}</i></li>' for e in D["education"])
    langs = "".join(f'<p class="ln">{E(L(l["name"], lang))}<i>{E(L(l["level"], lang))}</i></p>' for l in D["languages"])
    facts = "".join(f'<div><b>{E(f["value"])}</b><span>{E(L(f["label"], lang))}</span></div>' for f in D["facts"])
    return f"""<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><title>CV {E(D["name"])}</title><style>
@font-face{{font-family:B;src:url({fonts}/bricolage-grotesque-latin-standard-normal.woff2) format("woff2-variations");font-weight:200 800}}
@font-face{{font-family:B;src:url({fonts}/bricolage-grotesque-latin-ext-standard-normal.woff2) format("woff2-variations");font-weight:200 800;unicode-range:U+0100-024F}}
@page{{size:A4;margin:0}}
*{{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
html,body{{margin:0}}
body{{font:400 8.8pt/1.33 B,sans-serif;color:#0d2238;font-variation-settings:"opsz" 12}}
.page{{width:210mm;height:296.5mm;display:grid;grid-template-columns:1fr 64mm;overflow:hidden}}
.main{{padding:11mm 7mm 7mm 12mm}}
.side{{background:#0d2238;color:#dbe5ee;padding:11mm 7mm 7mm 7mm}}
h1{{font:760 25pt/1 B;letter-spacing:-.4pt;margin:0 0 1.5mm;font-variation-settings:"opsz" 96}}
.title{{font:600 11pt/1.2 B;color:#2f7fc1;margin:0 0 3mm}}
.summary{{margin:0 0 3mm;font-size:8.7pt}}
h2{{font:700 11pt/1 B;margin:0 0 2.2mm;padding-bottom:1.3mm;border-bottom:.4mm solid #0d2238;font-variation-settings:"opsz" 72}}
.side h2{{color:#fff;border-color:#2f7fc1;font-size:10pt}}
section{{margin-bottom:3.2mm}}
.job,.pj{{margin-bottom:2.2mm}}
.jt{{display:flex;justify-content:space-between;align-items:baseline;gap:3mm}}
.jt h3{{font:650 10pt/1.2 B;margin:0}}
.jt span{{font-size:8.2pt;color:#4b5d70;white-space:nowrap}}
.org{{margin:.2mm 0 .8mm;color:#4b5d70}}
.pj p{{margin:.3mm 0 0}} .pj i{{font-style:normal;color:#4b5d70}}
ul{{margin:0;padding-left:3.6mm}} li{{margin:.5mm 0}}
.photo{{width:26mm;height:26mm;border-radius:50%;object-fit:cover;object-position:50% 18%;margin:0 0 5mm;border:.6mm solid #2f7fc1}}
.side p{{margin:0 0 1.6mm}} .side b{{display:block;color:#fff;font-weight:600}}
.side a,.side .v{{color:#dbe5ee;text-decoration:none;font-size:8.4pt}}
.side ul{{list-style:none;padding:0}} .side li{{margin:0 0 1.1mm;font-size:8.4pt}} .side li i{{display:block;font-style:normal;color:#9fb3c6;font-size:8pt}}
.ln{{display:flex;justify-content:space-between}} .ln i{{font-style:normal;color:#9fb3c6}}
.facts{{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm;margin:0 0 3.5mm;padding:2mm 0;border-block:.3mm solid #d5dee6}}
.facts b{{display:block;font:760 15pt/1 B;color:#0d2238}} .facts span{{font-size:7.6pt;color:#4b5d70;line-height:1.2;display:block;margin-top:.8mm}}
.skills p{{margin:0 0 1.2mm}} .skills b{{font-weight:650}}
</style></head><body><div class="page">
<div class="main">
<h1>{E(D["name"])}</h1>
<p class="title">{E(L(D["title"], lang))}</p>
<p class="summary">{E(L(D["summary"], lang))}</p>
<div class="facts">{facts}</div>
<section><h2>{C["exp"]}</h2>{jobs}</section>
<section><h2>{C["projects"]}</h2>{proj}</section>
<section class="skills"><h2>{C["skills"]}</h2>{skills}</section>
</div>
<aside class="side">
<img class="photo" src="{(ROOT / 'img' / 'hamza-cv.jpg').as_uri()}" alt="">
<section><h2>{C["contact"]}</h2>
<p><b>{T["c_phone"]}</b><span class="v">{E(D["phone"])}</span></p>
<p><b>{T["c_email"]}</b><span class="v">{E(D["email"])}</span></p>
<p><b>{C["portfolio"]}</b><span class="v">{E(D["site"])}</span></p>
<p><b>GitHub</b><span class="v">github.com/ThegreatHamza</span></p>
<p><b>{C["civil"]}</b><span class="v">ingenieurhamza.vercel.app</span></p>
<p><b>{T["c_loc"]}</b><span class="v">{E(L(D["location"], lang))}</span></p></section>
<section><h2>{C["langs"]}</h2>{langs}</section>
<section><h2>{C["edu"]}</h2><ul>{degs}</ul></section>
<section><h2>{C["training"]}</h2><ul>{training}</ul></section>
</aside></div></body></html>"""


def find_chrome():
    for c in ("google-chrome", "chromium", "chromium-browser", "chrome"):
        if shutil.which(c):
            return shutil.which(c)
    sys.exit("Chrome/Chromium not found: install it or run with --no-pdf")


def main():
    (ROOT / "index.html").write_text(page("en"), encoding="utf-8")
    (ROOT / "fr").mkdir(exist_ok=True)
    (ROOT / "fr" / "index.html").write_text(page("fr"), encoding="utf-8")
    print("pages: index.html, fr/index.html")
    if "--no-pdf" in sys.argv:
        return
    chrome = find_chrome()
    (ROOT / "cv").mkdir(exist_ok=True)
    for lang in ("en", "fr"):
        src = ROOT / "tools" / f"cv-{lang}.html"
        src.write_text(cv_html(lang), encoding="utf-8")
        out = ROOT / "cv" / f"Hamza-Mohamed-Mahamoud-CV-Dev-{lang.upper()}.pdf"
        subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={out}", src.as_uri()], check=True, capture_output=True)
        print("pdf:", out.relative_to(ROOT))
    shutil.copyfile(ROOT / "cv" / "Hamza-Mohamed-Mahamoud-CV-Dev-EN.pdf", ROOT / "Hamza-Mohamed-Mahamoud-CV.pdf")


if __name__ == "__main__":
    main()
