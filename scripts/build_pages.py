"""Builds the case-study and service pages into public/.

Run from the repo root:  python scripts/build_pages.py
Edit CASES or SERVICES below, re-run, and commit the generated HTML.
"""
import html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
SITE = "https://techtonicflow.co.uk"
e = html.escape

# Each case study: key, area colour (ai/pp/ui/api/az/data/del), icon, sector,
# title, challenge, solution, outcome, tech, and the services it belongs to.
CASES = [
    dict(k="quote-to-contract", d="api", ico="layers", sector="Utilities supplier",
         title="Quote-to-contract platform connected to the CRM",
         challenge="Sales quotes were built by hand, re-keyed into the CRM and chased through to signed contract, with company and credit checks done in separate systems.",
         solution="An internal web app where staff pick an existing CRM opportunity, run company and credit checks, price the quote and publish it straight back to the CRM. Signed contracts are sent from approved e-signature templates through the API, with safeguards so a contract can never be sent twice.",
         outcome="One screen from opportunity to signed contract, with the CRM and contract status always in step.",
         tech=["C# / .NET web app", "CRM REST API", "E-signature API", "Credit reference API", "Azure"],
         services=["api-integration"]),
    dict(k="credit-decision-agent", d="ai", ico="shield", sector="Utilities supplier",
         title="Automated credit decisions inside the quoting agent",
         challenge="Every new business customer needed a credit check before a quote, and deciding whether to quote, decline or ask for a security deposit was a manual judgement.",
         solution="A credit check flow built on a credit reference agency's API (token, business search, then the limited-company or sole-trader report), exposed as a tool to a Copilot Studio quoting agent. It returns a single clear result: pass, deposit required with the amount, or fail.",
         outcome="Consistent, instant credit decisions applied to every quote, with the reasoning logged.",
         tech=["Copilot Studio", "Power Automate", "REST API", "MCP"],
         services=["copilot-studio", "api-integration"]),
    dict(k="payee-verification", d="az", ico="key", sector="Utilities supplier",
         title="Bank account verification web app on Azure",
         challenge="Refunds and direct debit changes relied on bank details customers had typed in, with no check that the account name actually matched.",
         solution="A production Azure web app that runs Confirmation of Payee checks against a UK bank's API over mutual TLS, applies fuzzy name matching to handle close matches, and for refund requests captures the extra details and hands them to a Power Automate flow for processing.",
         outcome="Bank details are verified before money moves, cutting the risk of misdirected payments.",
         tech=["Azure App Service", "C# / .NET", "mTLS", "Fuzzy matching", "Power Automate"],
         services=["api-integration"]),
    dict(k="loa-validation-agent", d="ai", ico="doc", sector="Utilities supplier",
         title="Letter of Authority validation agent",
         challenge="Third parties send Letters of Authority to act on customer accounts, and each one had to be read and checked by hand before access was granted.",
         solution="A Copilot Studio agent, called from a UiPath robot, that reads the PDF, checks the names against the account, finds the authorisation wording and signature, and returns structured JSON: pass or fail, who is authorised, for which company, and the start and end dates, with a reason for any rejection.",
         outcome="Letters are checked the same way every time, and only genuine exceptions reach a person.",
         tech=["Copilot Studio", "UiPath", "Structured JSON output", "Document AI"],
         services=["copilot-studio", "uipath-rpa", "document-processing"]),
    dict(k="broker-due-diligence", d="ai", ico="search", sector="Utilities supplier",
         title="Broker due diligence agent with a scored assessment",
         challenge="New third-party brokers had to be vetted before the business would work with them, which meant manual web research and Companies House checks.",
         solution="A web-searching Copilot Studio agent that confirms the company name and number match the register, checks mandatory criteria, reviews the website and financial signals, and returns a pass or fail for each criterion and an overall score out of 100, ready to drop into a flow.",
         outcome="A repeatable, evidence-backed vetting report for each broker in minutes rather than hours.",
         tech=["Copilot Studio", "Web search", "Companies House data", "Power Automate"],
         services=["copilot-studio"]),
    dict(k="executive-search-research", d="ai", ico="users", sector="Executive search firm",
         title="Multi-agent research pipeline for executive search briefs",
         challenge="Consultants spent hours researching each new search: the hiring company, its competitors and the people involved, then building a branded briefing deck by hand.",
         solution="A chain of AI agents triggered by an incoming email. One classifies the request (job description, brief, proposal or status report, including several at once), one extracts the role details from the email and attachments, others identify competitors by country, research executive profiles and pick logos and images. Power Automate then fills the slide templates and merges them in the right order into one deck.",
         outcome="A first-draft client briefing deck assembled automatically from a single email.",
         tech=["Copilot Studio", "AI Builder", "Power Automate", "PowerPoint automation", "SharePoint"],
         services=["copilot-studio", "power-automate"]),
    dict(k="recording-activity-log", d="az", ico="cloud", sector="Security services company",
         title="Call and screen recordings turned into a searchable activity log",
         challenge="The client recorded calls and screen activity but had no practical way to review what had happened across a working day.",
         solution="A pipeline that picks up recordings as they land in OneDrive, moves them to SharePoint, splits them into 30-minute chunks, transcribes them with Azure AI Speech and writes the results to a SQL database. A second phase used Azure AI Vision to turn screen recordings into a timestamped activity log.",
         outcome="Hours of recordings become a structured, searchable record of the day.",
         tech=["Power Automate", "Azure AI Speech", "Azure AI Vision", "Azure Functions", "Azure SQL"],
         services=["power-automate", "document-processing"]),
    dict(k="advisor-helper-agent", d="ai", ico="chat", sector="Utilities supplier",
         title="Customer service advisor assistant",
         challenge="Advisors switched between several billing system screens to answer a single customer question.",
         solution="A Copilot Studio agent that asks for the account number with an adaptive card, calls the billing system's APIs in the background and then answers advisors' questions about that account in plain English. A companion knowledge agent answers process questions from the internal user guides and links to the source document.",
         outcome="Advisors get answers in one conversation instead of navigating multiple systems.",
         tech=["Copilot Studio", "Adaptive Cards", "REST APIs", "SharePoint knowledge"],
         services=["copilot-studio", "api-integration"]),
    dict(k="phishing-check-agent", d="pp", ico="mail", sector="Utilities supplier",
         title="Automated checks for phishing alerts",
         challenge="Security alerts about targeted phishing emails each needed someone to look up whether the sender was a genuine customer and reply.",
         solution="A flow that reads each alert from a shared mailbox, uses an AI extraction agent to pull out the email address and account number, checks them against the billing system's APIs and sends a formatted reply confirming whether the address belongs to the account.",
         outcome="Alerts are answered within minutes, with no manual lookups.",
         tech=["Power Automate", "Copilot Studio", "REST APIs", "Outlook"],
         services=["power-automate", "copilot-studio"]),
    dict(k="direct-debit-automation", d="ui", ico="loop", sector="Utilities supplier",
         title="Direct debit set-up and changes through the billing APIs",
         challenge="Direct debit changes were keyed into the billing system one account at a time.",
         solution="A UiPath process with C# Invoke Code that takes a batch of mandates and, for each account, gets the current arrangement, cancels it if needed and creates the new fixed or variable direct debit through the billing system's APIs, writing a readable log line for every step.",
         outcome="Batches of direct debits processed unattended, with a full audit trail per account.",
         tech=["UiPath", "C# Invoke Code", "SOAP / REST APIs", "Orchestrator"],
         services=["uipath-rpa", "api-integration"]),
    dict(k="refund-payment-matching", d="data", ico="table", sector="Utilities supplier",
         title="Refund matching against bank payment files",
         challenge="Refunds had to be matched against very large BACS payment files, hundreds of thousands of rows long and often with malformed lines.",
         solution="A UiPath robot with a fast C# matching routine that reads the payment file defensively (handling rows with extra columns), finds each refund's customer reference within the payment details and writes the matched payment information back for reconciliation.",
         outcome="Reconciliation that used to take hours of spreadsheet work now runs in minutes.",
         tech=["UiPath", "C# Invoke Code", "CSV processing", "Azure file storage"],
         services=["uipath-rpa"]),
    dict(k="customer-record-updates", d="api", ico="plug", sector="Utilities supplier",
         title="Customer record updates through SOAP APIs",
         challenge="Requests to change customer names and contact roles arrived through a form and were updated manually in the billing system.",
         solution="Form submissions trigger a flow that formats and validates the data, then UiPath calls the billing system's SOAP APIs to fetch the account, identify the right contact role and update only the name fields, clearing or populating them exactly as required.",
         outcome="Requests are applied accurately and consistently, with nothing else on the record touched.",
         tech=["UiPath", "Power Automate", "SOAP APIs", "C#", "Microsoft Forms"],
         services=["uipath-rpa", "power-automate", "api-integration"]),
    dict(k="robot-operations-dashboard", d="ui", ico="chart", sector="Utilities supplier",
         title="Robot operations dashboard and alerting",
         challenge="There was no single view of which robots had run, failed or overrun across all Orchestrator folders.",
         solution="A scheduled flow that calls the Orchestrator API for every folder, collects the jobs from the last 12 hours and writes them to a SharePoint list dashboard, alongside adaptive-card alerts in Teams when a shared mailbox receives delivery failures.",
         outcome="The team sees robot health at a glance and hears about problems before users do.",
         tech=["UiPath Orchestrator API", "Power Automate", "SharePoint", "Teams adaptive cards"],
         services=["uipath-rpa", "power-automate"]),
    dict(k="high-volume-batches", d="ui", ico="queue", sector="Utilities supplier",
         title="High-volume customer processing in scheduled batches",
         challenge="A one-off project needed tens of thousands of customer accounts processed without overloading downstream systems or the team handling exceptions.",
         solution="A UiPath dispatcher that splits the data into batches of 100 and adds them to an Orchestrator queue with staggered postpone times, so performer robots work through them steadily across the day, with full exception handling and reporting on each item.",
         outcome="A large back-office exercise delivered by robots on a controlled, predictable schedule.",
         tech=["UiPath REFramework", "Orchestrator queues", "C#", "SQL"],
         services=["uipath-rpa"]),
    dict(k="secure-data-feeds", d="api", ico="server", sector="Utilities supplier",
         title="Secure data feeds: meter reads and insolvency monitoring",
         challenge="Key data sat behind certificate-secured APIs and public registers, and was being downloaded and checked by hand.",
         solution="A UiPath process that authenticates with a client certificate (mTLS), downloads meter read data into files and keeps a manifest so nothing is fetched twice. A second integration listens to the Companies House streaming API so changes such as insolvencies are picked up as they happen.",
         outcome="Reliable, hands-off data feeds instead of manual downloads and spot checks.",
         tech=["UiPath", "C#", "mTLS", "Streaming API", "REST"],
         services=["api-integration", "uipath-rpa"]),
    dict(k="form-data-extraction", d="del", ico="scan", sector="Utilities supplier",
         title="Move-in form extraction with AI Builder and UiPath",
         challenge="Customer move-in forms arrived as PDFs and every field, including tick boxes, had to be re-typed.",
         solution="An AI Builder prompt in Power Automate extracts every text field into a consistent structure, returning empty values where a field is missing, while UiPath's native PDF activities read the tick-box answers. The combined result is written to a SharePoint list for processing.",
         outcome="Forms are captured completely and consistently, ready for the next step without re-keying.",
         tech=["AI Builder", "Power Automate", "UiPath", "SharePoint"],
         services=["document-processing", "power-automate"]),
]

SERVICES = [
    dict(slug="copilot-studio", d="ai", ico="bot", nav="Copilot Studio",
         title="Copilot Studio AI Agent Development",
         meta="Freelance Copilot Studio developer in the UK. AI agents for Teams and Microsoft 365 Copilot that answer from your data and take action through flows and APIs.",
         h1="Copilot Studio agents that do real work",
         lede="I build Copilot Studio agents that answer questions from your own data and take action: checking documents, calling your systems' APIs and handing over to a person when they should.",
         points=[("Agents grounded in your data", "SharePoint, Dataverse, websites and internal guides, with answers that link back to the source."),
                 ("Agents that take action", "Agent flows, connectors, MCP servers and REST APIs so an agent can check, update and create records."),
                 ("Structured outputs for automation", "Agents that return clean JSON, so robots and flows can act on the result without a person in between."),
                 ("Production ready", "Clear prompts, testing, authentication, adaptive cards and hand-off, published to Teams or Microsoft 365 Copilot.")]),
    dict(slug="power-automate", d="pp", ico="zap", nav="Power Automate",
         title="Power Automate Consultant",
         meta="Freelance Power Automate consultant in the UK. Cloud and desktop flows for Outlook, SharePoint, Teams and Excel, built properly with solutions and pipelines.",
         h1="Power Automate flows that keep running",
         lede="I design and build Power Automate cloud and desktop flows that take routine work off your team: mailbox triage, approvals, document generation and keeping systems in sync.",
         points=[("Mailboxes and approvals", "Shared mailbox monitoring, classification, approvals and alerts in Teams with adaptive cards."),
                 ("Documents generated for you", "Word and PowerPoint built from templates, merged in the right order and filed automatically."),
                 ("Connected to everything", "HTTP actions, custom connectors and APIs when the standard connectors are not enough."),
                 ("Built for production", "Solutions, environment variables, error handling and deployment pipelines from day one.")]),
    dict(slug="uipath-rpa", d="ui", ico="pointer", nav="UiPath RPA",
         title="UiPath RPA Developer",
         meta="Freelance UiPath RPA developer in the UK. REFramework robots with Orchestrator queues, C# Invoke Code, API calls and reliable UI automation, run unattended.",
         h1="UiPath robots built to run unattended",
         lede="I'm a certified UiPath developer building REFramework robots that process high volumes reliably, from back-office batch work to legacy systems with no API.",
         points=[("REFramework and queues", "Dispatcher and performer processes, retries, exception handling and reporting on every item."),
                 ("Fast C# where it counts", "Invoke Code for heavy data work, matching and API calls that would be slow as activities."),
                 ("APIs before screens", "Calling SOAP and REST APIs from robots, and stable UI automation where there is no other way in."),
                 ("Operations and monitoring", "Orchestrator triggers, credentials, dashboards and alerts so robots run without supervision.")]),
    dict(slug="api-integration", d="api", ico="plug", nav="API integration",
         title="API & System Integration",
         meta="Freelance API integration developer in the UK. REST, SOAP, webhooks, Microsoft Graph and custom connectors linking your CRM, billing and finance systems.",
         h1="Your systems, talking to each other",
         lede="I connect CRMs, billing systems, banks, credit agencies and Microsoft 365 through their APIs, so data moves automatically and reliably instead of being re-keyed.",
         points=[("REST and SOAP", "OAuth 2.0, API keys, client certificates (mTLS), paging, rate limits and retries handled properly."),
                 ("Web apps when needed", "Internal .NET web apps on Azure where a process needs its own screen."),
                 ("Microsoft Graph and connectors", "Custom connectors and Graph calls for anything the standard connectors cannot do."),
                 ("Streaming and webhooks", "Event-driven integrations that react as soon as something changes.")]),
    dict(slug="document-processing", d="del", ico="scan", nav="Document processing",
         title="AI Document Processing",
         meta="AI document processing in the UK. Invoices, forms, letters and recordings read automatically with AI Builder, Azure AI and UiPath, with human checks where needed.",
         h1="Documents read for you, checked properly",
         lede="I automate the reading of PDFs, forms, letters and recordings with AI Builder, Azure AI and UiPath, with validation and a human check for anything uncertain.",
         points=[("Forms and PDFs", "Every field extracted into a consistent structure, including tick boxes and missing values."),
                 ("Judgement, not just extraction", "AI that assesses a document against your rules and explains any rejection."),
                 ("Audio and video too", "Recordings transcribed and summarised with Azure AI Speech and Vision."),
                 ("Straight into your systems", "Results written to SharePoint, SQL or your line-of-business apps automatically.")]),
]

AREA_LABEL = {"ai": "AI & Copilot", "pp": "Power Platform", "ui": "UiPath", "api": "APIs", "az": "Azure", "data": "Data & SQL", "del": "Document AI"}

index_html = (PUBLIC / "index.html").read_text(encoding="utf-8")
SPRITE = re.search(r'  <svg class="sprite".*?\n  </svg>\n', index_html, re.S).group(0)
FONTS = re.search(r'  <link rel="preconnect".*?site\.css">\n', index_html, re.S).group(0)


def icon(name):
    return f'<svg class="i"><use href="#i-{name}"/></svg>'


def page(path, title, meta, body, crumbs):
    url = SITE + path
    crumb_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + p} for i, (n, p) in enumerate(crumbs)]}
    services_nav = "".join(f'<a href="/services/{s["slug"]}/">{e(s["nav"])}</a>' for s in SERVICES)
    return f'''<!doctype html>
<html lang="en-GB">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(meta)}">
  <meta name="theme-color" content="#0C1022">
  <link rel="canonical" href="{url}">
  <meta property="og:url" content="{url}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(meta)}">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
{FONTS}  <script type="application/ld+json">{json.dumps(crumb_ld)}</script>
</head>
<body class="sub">
{SPRITE}
  <a class="skip" href="#main">Skip to content</a>
  <header class="top">
    <div class="wrap top-inner">
      <a class="brand" href="/" aria-label="TechTonicFlow home"><img src="/assets/logo.svg" alt="TechTonicFlow" width="177" height="56"></a>
      <nav aria-label="Main">
        <a href="/#capabilities">Capabilities</a>
        <a href="/case-studies/">Case studies</a>
        <a href="/#process">Process</a>
        <a class="nav-cta" href="/#contact">{icon("send")}Start a project</a>
      </nav>
    </div>
  </header>

  <main id="main">
{body}
    <section class="cta-band">
      <div class="wrap cta-inner">
        <div>
          <h2>Got a process like this?</h2>
          <p>Describe it in a few lines and I'll reply with how I'd approach it.</p>
        </div>
        <div class="hero-actions">
          <a class="btn" href="/#contact">{icon("send")}Start a project</a>
          <a class="btn btn-ghost" href="/book" target="_blank" rel="noopener">{icon("clock")}Book a call</a>
        </div>
      </div>
    </section>
  </main>

  <footer class="foot">
    <div class="wrap foot-inner">
      <img src="/assets/logo.svg" alt="TechTonicFlow" width="177" height="56">
      <div class="foot-links">
        {services_nav}
        <a href="/case-studies/">Case studies</a>
        <a href="mailto:stephen@techtonicflow.com">stephen@techtonicflow.com</a>
      </div>
      <p class="copy">&copy; 2026 TechTonicFlow</p>
    </div>
  </footer>
</body>
</html>
'''


def case_card(c, heading="h3"):
    tags = "".join(f"<li>{e(t)}</li>" for t in c["tech"])
    return f'''        <article class="cap cs" id="{c["k"]}" data-d="{c["d"]}">
          <span class="ico">{icon(c["ico"])}</span>
          <p class="cs-sector">{e(c["sector"])}</p>
          <{heading}>{e(c["title"])}</{heading}>
          <dl>
            <dt>The problem</dt><dd>{e(c["challenge"])}</dd>
            <dt>What I built</dt><dd>{e(c["solution"])}</dd>
            <dt>The result</dt><dd>{e(c["outcome"])}</dd>
          </dl>
          <ul class="tags">{tags}</ul>
        </article>'''


def hero(kicker, h1, lede, crumbs, d=None):
    trail = " <span>/</span> ".join(
        f'<a href="{p}">{e(n)}</a>' for n, p in crumbs[:-1]) + f' <span>/</span> <span aria-current="page">{e(crumbs[-1][0])}</span>'
    dd = f' data-d="{d}"' if d else ""
    return f'''    <section class="page-hero"{dd}>
      <div class="wrap">
        <nav class="crumbs" aria-label="Breadcrumb">{trail}</nav>
        <p class="kicker">{e(kicker)}</p>
        <h1>{e(h1)}</h1>
        <p class="lede">{e(lede)}</p>
      </div>
    </section>
'''


def write(path, content):
    out = PUBLIC / path.strip("/") / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")


# Case studies page
cs_crumbs = [("Home", "/"), ("Case studies", "/case-studies/")]
filters = "".join(
    f'<a class="chip" href="/services/{s["slug"]}/" data-d="{s["d"]}">{icon(s["ico"])}{e(s["nav"])}</a>' for s in SERVICES)
cs_body = hero("Case studies", "Automations I've designed, built and supported",
               f"{len(CASES)} real projects across utilities, executive search and security services. Client names and identifying details are left out; the problems and the solutions are real.",
               cs_crumbs) + f'''    <section class="cs-list">
      <div class="wrap">
        <div class="filters cs-links" aria-label="Browse by service">{filters}</div>
        <div class="cs-grid">
{chr(10).join(case_card(c, "h2") for c in CASES)}
        </div>
      </div>
    </section>
'''
write("/case-studies/", page("/case-studies/", "Automation case studies · TechTonicFlow",
                             "Real UiPath, Power Automate, Copilot Studio and API integration projects: AI agents, robots, document processing and system integrations, built and supported in production.",
                             cs_body, cs_crumbs))

# Service pages
for s in SERVICES:
    crumbs = [("Home", "/"), ("Services", "/#capabilities"), (s["nav"], f'/services/{s["slug"]}/')]
    related = [c for c in CASES if s["slug"] in c["services"]]
    points = "".join(
        f'\n          <article class="cap" data-d="{s["d"]}"><span class="ico">{icon("check")}</span><h3>{e(a)}</h3><p>{e(b)}</p></article>' for a, b in s["points"])
    others = "".join(
        f'<a class="chip" href="/services/{o["slug"]}/" data-d="{o["d"]}">{icon(o["ico"])}{e(o["nav"])}</a>' for o in SERVICES if o is not s)
    service_ld = {"@context": "https://schema.org", "@type": "Service", "name": s["title"], "description": s["meta"],
                  "areaServed": "GB", "url": f'{SITE}/services/{s["slug"]}/',
                  "provider": {"@type": "ProfessionalService", "name": "TechTonicFlow", "url": SITE + "/"}}
    body = hero(s["title"], s["h1"], s["lede"], crumbs, s["d"]) + f'''    <section class="svc-points">
      <div class="wrap">
        <header class="sec-head"><h2>What I build</h2><p>Designed, built, tested and supported into production by one person, so nothing gets lost between teams.</p></header>
        <div class="cap-grid">{points}
        </div>
      </div>
    </section>
    <section class="cs-list">
      <div class="wrap">
        <header class="sec-head"><h2>Related case studies</h2><p>Projects where this was part of the solution. <a href="/case-studies/">See all {len(CASES)} case studies</a>.</p></header>
        <div class="cs-grid">
{chr(10).join(case_card(c) for c in related)}
        </div>
        <div class="filters cs-links" aria-label="Other services">{others}</div>
      </div>
    </section>
    <script type="application/ld+json">{json.dumps(service_ld)}</script>
'''
    write(f'/services/{s["slug"]}/', page(f'/services/{s["slug"]}/', f'{s["title"]} · TechTonicFlow', s["meta"], body, crumbs))

# Sitemap
urls = ["/", "/case-studies/"] + [f'/services/{s["slug"]}/' for s in SERVICES]
(PUBLIC / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>2026-11-29</lastmod>\n  </url>\n" for u in urls) +
    "</urlset>\n", encoding="utf-8")
print("built", len(urls), "pages")
