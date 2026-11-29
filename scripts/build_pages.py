"""Builds the case-study and service pages into public/.

Run from the repo root:  python scripts/build_pages.py
Edit CASES, SERVICES or LIFECYCLE below, re-run, and commit the generated HTML.
Skill cards live in scripts/skills.json. The homepage tiles and lifecycle sections
are regenerated between their <!-- ...:start --> and <!-- ...:end --> markers.
"""
import hashlib, html, json, math, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
SITE = "https://techtonicflow.co.uk"
e = html.escape

# Each case study: key, area colour (ai/pp/ui/api/az/data/del), icon, sector,
# title, challenge, solution, outcome, tech, and the services it belongs to.
CASES = [
    dict(k="quote-to-contract", d="api", ico="layers", sector="Sales operations",
         title="Quote-to-contract platform connected to the CRM",
         challenge="Sales quotes were built by hand, re-keyed into the CRM and chased through to signed contract, with company and credit checks done in separate systems.",
         solution="An internal web app where staff pick an existing CRM opportunity, run company and credit checks, price the quote and publish it straight back to the CRM. Signed contracts are sent from approved e-signature templates through the API, with safeguards so a contract can never be sent twice.",
         outcome="One screen from opportunity to signed contract, with the CRM and contract status always in step.",
         tech=["C# / .NET web app", "CRM REST API", "E-signature API", "Credit reference API", "Azure"],
         services=["api-integration", "azure"]),
    dict(k="credit-decision-agent", d="ai", ico="shield", sector="Credit risk",
         title="Automated credit decisions inside the quoting agent",
         challenge="Every new business customer needed a credit check before a quote, and deciding whether to quote, decline or ask for a security deposit was a manual judgement.",
         solution="A credit check flow built on a credit reference agency's API (token, business search, then the limited-company or sole-trader report), exposed as a tool to a Copilot Studio quoting agent. It returns a single clear result: pass, deposit required with the amount, or fail.",
         outcome="Consistent, instant credit decisions applied to every quote, with the reasoning logged.",
         tech=["Copilot Studio", "Power Automate", "REST API", "MCP"],
         services=["copilot-studio", "api-integration"]),
    dict(k="payee-verification", d="az", ico="key", sector="Finance operations",
         title="Bank account verification web app on Azure",
         challenge="Refunds and direct debit changes relied on bank details customers had typed in, with no check that the account name actually matched.",
         solution="A production Azure web app that runs Confirmation of Payee checks against a UK bank's API over mutual TLS, applies fuzzy name matching to handle close matches, and for refund requests captures the extra details and hands them to a Power Automate flow for processing.",
         outcome="Bank details are verified before money moves, cutting the risk of misdirected payments.",
         tech=["Azure App Service", "C# / .NET", "mTLS", "Fuzzy matching", "Power Automate"],
         services=["azure", "api-integration"]),
    dict(k="loa-validation-agent", d="ai", ico="doc", sector="Compliance",
         title="Letter of Authority validation agent",
         challenge="Third parties send Letters of Authority to act on customer accounts, and each one had to be read and checked by hand before access was granted.",
         solution="A Copilot Studio agent, called from a UiPath robot, that reads the PDF, checks the names against the account, finds the authorisation wording and signature, and returns structured JSON: pass or fail, who is authorised, for which company, and the start and end dates, with a reason for any rejection.",
         outcome="Letters are checked the same way every time, and only genuine exceptions reach a person.",
         tech=["Copilot Studio", "UiPath", "Structured JSON output", "Document AI"],
         services=["copilot-studio", "uipath-rpa", "document-processing"]),
    dict(k="broker-due-diligence", d="ai", ico="search", sector="Compliance",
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
         services=["azure", "power-automate", "document-processing", "data-sql"]),
    dict(k="advisor-helper-agent", d="ai", ico="chat", sector="Customer service",
         title="Customer service advisor assistant",
         challenge="Advisors switched between several billing system screens to answer a single customer question.",
         solution="A Copilot Studio agent that asks for the account number with an adaptive card, calls the billing system's APIs in the background and then answers advisors' questions about that account in plain English. A companion knowledge agent answers process questions from the internal user guides and links to the source document.",
         outcome="Advisors get answers in one conversation instead of navigating multiple systems.",
         tech=["Copilot Studio", "Adaptive Cards", "REST APIs", "SharePoint knowledge"],
         services=["copilot-studio", "api-integration"]),
    dict(k="phishing-check-agent", d="pp", ico="mail", sector="IT security",
         title="Automated checks for phishing alerts",
         challenge="Security alerts about targeted phishing emails each needed someone to look up whether the sender was a genuine customer and reply.",
         solution="A flow that reads each alert from a shared mailbox, uses an AI extraction agent to pull out the email address and account number, checks them against the billing system's APIs and sends a formatted reply confirming whether the address belongs to the account.",
         outcome="Alerts are answered within minutes, with no manual lookups.",
         tech=["Power Automate", "Copilot Studio", "REST APIs", "Outlook"],
         services=["power-automate", "copilot-studio"]),
    dict(k="direct-debit-automation", d="ui", ico="loop", sector="Finance operations",
         title="Direct debit set-up and changes through the billing APIs",
         challenge="Direct debit changes were keyed into the billing system one account at a time.",
         solution="A UiPath process with C# Invoke Code that takes a batch of mandates and, for each account, gets the current arrangement, cancels it if needed and creates the new fixed or variable direct debit through the billing system's APIs, writing a readable log line for every step.",
         outcome="Batches of direct debits processed unattended, with a full audit trail per account.",
         tech=["UiPath", "C# Invoke Code", "SOAP / REST APIs", "Orchestrator"],
         services=["uipath-rpa", "api-integration"]),
    dict(k="refund-payment-matching", d="data", ico="table", sector="Finance operations",
         title="Refund matching against bank payment files",
         challenge="Refunds had to be matched against very large BACS payment files, hundreds of thousands of rows long and often with malformed lines.",
         solution="A UiPath robot with a fast C# matching routine that reads the payment file defensively (handling rows with extra columns), finds each refund's customer reference within the payment details and writes the matched payment information back for reconciliation.",
         outcome="Reconciliation that used to take hours of spreadsheet work now runs in minutes.",
         tech=["UiPath", "C# Invoke Code", "CSV processing", "Azure file storage"],
         services=["uipath-rpa", "data-sql"]),
    dict(k="customer-record-updates", d="api", ico="plug", sector="Customer service",
         title="Customer record updates through SOAP APIs",
         challenge="Requests to change customer names and contact roles arrived through a form and were updated manually in the billing system.",
         solution="Form submissions trigger a flow that formats and validates the data, then UiPath calls the billing system's SOAP APIs to fetch the account, identify the right contact role and update only the name fields, clearing or populating them exactly as required.",
         outcome="Requests are applied accurately and consistently, with nothing else on the record touched.",
         tech=["UiPath", "Power Automate", "SOAP APIs", "C#", "Microsoft Forms"],
         services=["uipath-rpa", "power-automate", "api-integration"]),
    dict(k="robot-operations-dashboard", d="ui", ico="chart", sector="Automation operations",
         title="Robot operations dashboard and alerting",
         challenge="There was no single view of which robots had run, failed or overrun across all Orchestrator folders.",
         solution="A scheduled flow that calls the Orchestrator API for every folder, collects the jobs from the last 12 hours and writes them to a SharePoint list dashboard, alongside adaptive-card alerts in Teams when a shared mailbox receives delivery failures.",
         outcome="The team sees robot health at a glance and hears about problems before users do.",
         tech=["UiPath Orchestrator API", "Power Automate", "SharePoint", "Teams adaptive cards"],
         services=["uipath-rpa", "power-automate", "data-sql"]),
    dict(k="high-volume-batches", d="ui", ico="queue", sector="Back-office operations",
         title="High-volume customer processing in scheduled batches",
         challenge="A one-off project needed tens of thousands of customer accounts processed without overloading downstream systems or the team handling exceptions.",
         solution="A UiPath dispatcher that splits the data into batches of 100 and adds them to an Orchestrator queue with staggered postpone times, so performer robots work through them steadily across the day, with full exception handling and reporting on each item.",
         outcome="A large back-office exercise delivered by robots on a controlled, predictable schedule.",
         tech=["UiPath REFramework", "Orchestrator queues", "C#", "SQL"],
         services=["uipath-rpa", "data-sql"]),
    dict(k="secure-data-feeds", d="api", ico="server", sector="Data operations",
         title="Secure data feeds and insolvency monitoring",
         challenge="Key data sat behind certificate-secured APIs and public registers, and was being downloaded and checked by hand.",
         solution="A UiPath process that authenticates with a client certificate (mTLS), downloads operational data into files and keeps a manifest so nothing is fetched twice. A second integration listens to the Companies House streaming API so changes such as insolvencies are picked up as they happen.",
         outcome="Reliable, hands-off data feeds instead of manual downloads and spot checks.",
         tech=["UiPath", "C#", "mTLS", "Streaming API", "REST"],
         services=["api-integration", "uipath-rpa"]),
    dict(k="form-data-extraction", d="del", ico="scan", sector="Customer onboarding",
         title="Onboarding form extraction with AI Builder and UiPath",
         challenge="Customer onboarding forms arrived as PDFs and every field, including tick boxes, had to be re-typed.",
         solution="An AI Builder prompt in Power Automate extracts every text field into a consistent structure, returning empty values where a field is missing, while UiPath's native PDF activities read the tick-box answers. The combined result is written to a SharePoint list for processing.",
         outcome="Forms are captured completely and consistently, ready for the next step without re-keying.",
         tech=["AI Builder", "Power Automate", "UiPath", "SharePoint"],
         services=["document-processing", "power-automate"]),
]

# One entry per system tile on the homepage. "skills" picks cards from skills.json by title.
SERVICES = [
    dict(slug="copilot-studio", d="ai", ico="bot", nav="Copilot Studio",
         tile="AI agents in Teams that answer from your data and take action.",
         title="Copilot Studio AI Agent Development",
         meta="Freelance Copilot Studio developer in the UK. AI agents for Teams and Microsoft 365 Copilot that answer from your data and take action through flows and APIs.",
         h1="Copilot Studio agents that do real work",
         lede="Agents that answer questions from your own data and take action: checking documents, calling your systems and handing over to a person when they should.",
         benefits=["Answers in seconds from your own policies, guides and systems",
                   "Routine requests handled end to end inside Teams",
                   "Structured decisions your robots and flows can act on",
                   "Hand-off to a person whenever the agent isn't sure"],
         skills=["Copilot Studio agents in production", "Agents that take action", "Generative AI inside workflows", "Agentic automation"]),
    dict(slug="power-automate", d="pp", ico="zap", nav="Power Automate",
         tile="Cloud and desktop flows across Outlook, SharePoint, Teams and Excel.",
         title="Power Automate Consultant",
         meta="Freelance Power Automate consultant in the UK. Cloud and desktop flows for Outlook, SharePoint, Teams and Excel, built properly with solutions and pipelines.",
         h1="Power Automate flows that keep running",
         lede="Flows that take routine work off your team: mailbox triage, approvals, document generation and keeping your systems in sync.",
         benefits=["Hours of copying, pasting and email handling removed every week",
                   "Built on the Microsoft 365 licences you already pay for",
                   "Approvals and alerts in Teams and Outlook, where your team already works",
                   "Packaged as proper solutions, so changes are safe to deploy"],
         skills=["Power Automate cloud flows", "Power Automate Desktop", "Power Apps and Dataverse", "Governance and ALM"]),
    dict(slug="uipath-rpa", d="ui", ico="pointer", nav="UiPath RPA",
         tile="REFramework robots that run unattended, including systems with no API.",
         title="UiPath RPA Developer",
         meta="Freelance UiPath RPA developer in the UK. REFramework robots with Orchestrator queues, C# Invoke Code, API calls and reliable UI automation, run unattended.",
         h1="UiPath robots built to run unattended",
         lede="Certified UiPath development: REFramework robots that process high volumes reliably, from back-office batch work to legacy systems with no API.",
         benefits=["Automates systems with no API, including legacy, SAP and Citrix apps",
                   "Runs unattended, day and night, at high volume",
                   "Every item tracked, retried and reported",
                   "Exceptions routed to the right person, never lost"],
         skills=["REFramework and queues", "UI automation that doesn't break", "Browser and portal automation", "Orchestrator and operations", "Agentic automation"]),
    dict(slug="api-integration", d="api", ico="plug", nav="APIs & integration",
         tile="REST, SOAP, Graph and webhooks linking your CRM, billing and finance.",
         title="API & System Integration",
         meta="Freelance API integration developer in the UK. REST, SOAP, webhooks, Microsoft Graph and custom connectors linking your CRM, billing and finance systems.",
         h1="Your systems, talking to each other",
         lede="CRMs, billing systems, banks, credit agencies and Microsoft 365 connected through their APIs, so data moves automatically instead of being re-keyed.",
         benefits=["No more re-keying between CRM, finance and operational systems",
                   "Data in real time instead of overnight exports",
                   "Faster and sturdier than automating screens",
                   "Secure by design: OAuth, client certificates and Key Vault"],
         skills=["REST APIs and webhooks", "Microsoft Graph API", "Custom connectors", "Third-party integration", "Scripting and glue code"]),
    dict(slug="azure", d="az", ico="cloud", nav="Azure",
         tile="Web apps, Functions and secure hosting for automations in your tenant.",
         title="Azure Automation & Web Apps",
         meta="Freelance Azure developer in the UK. Web apps, Azure Functions, Logic Apps, Service Bus and Key Vault to host and secure your automations.",
         h1="Azure that your automations can rely on",
         lede="The cloud side of automation: internal web apps, Functions, messaging and secrets, deployed properly and monitored.",
         benefits=["Automations hosted securely in your own Microsoft tenant",
                   "Scales from a few runs a day to thousands",
                   "Secrets kept in Key Vault, never in code",
                   "Monitoring and alerts so problems are spotted early"],
         skills=["Azure Web Apps", "Azure Functions and Logic Apps", "Messaging and storage", "Identity and secrets", "DevOps and deployment", "Monitoring and alerting"]),
    dict(slug="data-sql", d="data", ico="db", nav="Data & SQL",
         tile="SQL, pipelines, reconciliation and Power BI reporting.",
         title="Data, SQL & Reporting",
         meta="Freelance SQL and data developer in the UK. T-SQL, data pipelines, reconciliation, Power Query and Power BI reporting for your automations.",
         h1="Data you can trust, ready when you need it",
         lede="The data behind your automations: SQL queries and stored procedures, pipelines, reconciliation and reporting that refreshes itself.",
         benefits=["One reliable source of truth for reporting",
                   "Reconciliations that run in minutes, not hours",
                   "Data quality checks before anything is posted",
                   "Dashboards that refresh themselves"],
         skills=["Azure SQL and SQL Server", "Data pipelines", "Excel and Power Query", "Reporting and Power BI", "Reconciliation and data quality"]),
    dict(slug="document-processing", d="del", ico="scan", nav="Document AI",
         tile="Invoices, forms, letters and recordings read and checked by AI.",
         title="AI Document Processing",
         meta="AI document processing in the UK. Invoices, forms, letters and recordings read automatically with AI Builder, Azure AI and UiPath, with human checks where needed.",
         h1="Documents read for you, checked properly",
         lede="PDFs, forms, letters and recordings read automatically with AI Builder, Azure AI and UiPath, with validation and a human check for anything uncertain.",
         benefits=["No more re-typing PDFs, forms and emails",
                   "Every document checked against your rules the same way",
                   "People only review what the AI is unsure about",
                   "Results flow straight into your systems"],
         skills=["AI Builder and document processing", "Document Understanding", "Generative AI inside workflows"]),
]

SKILLS = {k["title"]: k for k in json.loads((ROOT / "scripts" / "skills.json").read_text(encoding="utf-8"))}

LIFECYCLE = [
    ("del", "search", "Discover", "Analyst", "Walk through the process with your team, measure volumes and effort, and agree what is worth automating."),
    ("pp", "pencil", "Analyse & design", "Analyst", "As-is and to-be process maps, a design document and the right platform for each step, signed off before build."),
    ("ui", "code", "Build", "Developer", "Short sprints with regular demos, so you see working automation early and can steer it."),
    ("api", "test", "Test", "Developer", "Test plans covering edge cases and exceptions, then user acceptance testing with your team."),
    ("az", "rocket", "Deploy", "Developer", "Release plan, runbook and a tested rollback route, deployed through proper pipelines."),
    ("data", "heart", "Support & improve", "Support", "Hypercare, monitoring and alerts, then improvements that feed the next round of discovery."),
]

index_path = PUBLIC / "index.html"
index_html = index_path.read_text(encoding="utf-8")


def vhash(path):
    return hashlib.sha1((PUBLIC / path).read_bytes()).hexdigest()[:8]


CSS_V, JS_V = vhash("assets/site.css"), vhash("assets/site.js")
SPRITE = re.search(r'  <svg class="sprite".*?\n  </svg>\n', index_html, re.S).group(0)
FONTS = re.search(r'  <link rel="preconnect".*?site\.css[^"]*">\n', index_html, re.S).group(0)
FONTS = re.sub(r'site\.css[^"]*"', f'site.css?v={CSS_V}"', FONTS)


def icon(name):
    return f'<svg class="i"><use href="#i-{name}"/></svg>'


def lifecycle_svg():
    cx = cy = 300
    R = 215
    nodes, arcs = [], []
    n = len(LIFECYCLE)
    for i, (d, ico, name, role, _) in enumerate(LIFECYCLE):
        a = math.radians(-90 + i * 360 / n)
        x, y = cx + R * math.cos(a), cy + R * math.sin(a)
        words = name.replace("& ", "&amp;_").split(" ")
        lines = [w.replace("&amp;_", "&amp; ") for w in words]
        ty = y + 4 - (len(lines) - 1) * 9
        label = "".join(f'<tspan x="{x:.1f}" dy="{0 if j == 0 else 18}">{t}</tspan>' for j, t in enumerate(lines))
        nodes.append(f'<g class="lc-node" data-d="{d}"><circle cx="{x:.1f}" cy="{y:.1f}" r="62"/>'
                     f'<text class="lc-num" x="{x:.1f}" y="{y - 30:.1f}">0{i + 1}</text>'
                     f'<text class="lc-name" x="{x:.1f}" y="{ty:.1f}">{label}</text>'
                     f'<text class="lc-role" x="{x:.1f}" y="{y + 40:.1f}">{role.upper()}</text></g>')
        a1, a2 = a + math.radians(19), a + math.radians(360 / n - 19)
        x1, y1 = cx + R * math.cos(a1), cy + R * math.sin(a1)
        x2, y2 = cx + R * math.cos(a2), cy + R * math.sin(a2)
        arcs.append(f'<path class="lc-arc" d="M{x1:.1f},{y1:.1f} A{R},{R} 0 0 1 {x2:.1f},{y2:.1f}" marker-end="url(#lc-arrow)"/>')
    return f'''<svg class="lc-svg" viewBox="0 0 600 600" role="img" aria-labelledby="lc-title">
            <title id="lc-title">Automation lifecycle: discover, analyse and design, build, test, deploy, support and improve, then back to discover.</title>
            <defs><marker id="lc-arrow" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z"/></marker></defs>
            {"".join(arcs)}
            <text class="lc-centre-k" x="300" y="268">END TO END</text>
            <text class="lc-centre" x="300" y="304">Automation</text>
            <text class="lc-centre" x="300" y="338">lifecycle</text>
            {"".join(nodes)}
          </svg>'''


def lifecycle_section():
    items = "".join(
        f'\n            <li data-d="{d}"><span class="ico">{icon(ico)}</span><div><h3><span class="lc-n">0{i + 1}</span>{name.replace("&", "&amp;")} <em>{role}</em></h3><p>{e(text)}</p></div></li>'
        for i, (d, ico, name, role, text) in enumerate(LIFECYCLE))
    return f'''    <section id="process" class="process lifecycle">
      <div class="wrap">
        <header class="sec-head">
          <h2>The whole automation lifecycle, from one person</h2>
          <p>I worked as a systems analyst, then an automation analyst, before building automations myself. So I can run every stage, from finding the right process to keeping it running, or join at whichever stage you need.</p>
        </header>
        <div class="lc-grid">
          {lifecycle_svg()}
          <ol class="lc-list">{items}
          </ol>
        </div>
      </div>
    </section>
'''


def tiles_section():
    tiles = "".join(
        f'''
          <a class="tile" href="/services/{s["slug"]}/" data-d="{s["d"]}">
            <span class="ico">{icon(s["ico"])}</span>
            <h3>{e(s["nav"])}</h3>
            <p>{e(s["tile"])}</p>
            <span class="tile-meta">{len(s["skills"])} skills · {sum(1 for c in CASES if s["slug"] in c["services"])} case studies {icon("arrow")}</span>
          </a>''' for s in SERVICES)
    return f'''    <section id="services" class="services">
      <div class="wrap">
        <header class="sec-head">
          <h2>Pick a system to see what I can do</h2>
          <p>Each one opens the benefits, the skills behind it and real case studies. Most projects combine several. <a href="/case-studies/">See all {len(CASES)} case studies</a>.</p>
        </header>
        <div class="tile-grid">{tiles}
          <a class="tile tile-all" href="/case-studies/">
            <span class="ico">{icon("briefcase")}</span>
            <h3>All case studies</h3>
            <p>{len(CASES)} anonymised projects across finance, customer service, compliance, sales and research.</p>
            <span class="tile-meta">Browse them {icon("arrow")}</span>
          </a>
        </div>
      </div>
    </section>
'''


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
        <a href="/#services">Services</a>
        <a href="/case-studies/">Case studies</a>
        <a href="/#process">Lifecycle</a>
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
    return f'''          <article class="case" id="{c["k"]}" data-d="{c["d"]}">
            <div class="case-top"><span class="ico">{icon(c["ico"])}</span><span class="case-sector">{e(c["sector"])}</span></div>
            <{heading}>{e(c["title"])}</{heading}>
            <p class="case-out">{e(c["outcome"])}</p>
            <ul class="tags">{tags}</ul>
            <details>
              <summary>Read the case study</summary>
              <div class="case-body">
                <h4>The problem</h4><p>{e(c["challenge"])}</p>
                <h4>What I built</h4><p>{e(c["solution"])}</p>
              </div>
            </details>
          </article>'''


def hero(kicker, h1, lede, crumbs, d=None, extra=""):
    trail = " <span>/</span> ".join(
        f'<a href="{p}">{e(n)}</a>' for n, p in crumbs[:-1]) + f' <span>/</span> <span aria-current="page">{e(crumbs[-1][0])}</span>'
    dd = f' data-d="{d}"' if d else ""
    return f'''    <section class="page-hero"{dd}>
      <div class="wrap">
        <nav class="crumbs" aria-label="Breadcrumb">{trail}</nav>
        <p class="kicker">{e(kicker)}</p>
        <h1>{e(h1)}</h1>
        <p class="lede">{e(lede)}</p>{extra}
      </div>
    </section>
'''


def write(path, content):
    out = PUBLIC / path.strip("/") / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")


def chips(exclude=None):
    return "".join(
        f'<a class="chip" href="/services/{s["slug"]}/" data-d="{s["d"]}">{icon(s["ico"])}{e(s["nav"])}</a>'
        for s in SERVICES if s is not exclude)


# Case studies page
cs_crumbs = [("Home", "/"), ("Case studies", "/case-studies/")]
cs_body = hero("Case studies", "Automations I've designed, built and supported",
               f"{len(CASES)} real projects across finance, customer service, compliance, sales and research. Client names and identifying details are left out; the problems and the solutions are real.",
               cs_crumbs) + f'''    <section class="cs-list">
      <div class="wrap">
        <div class="filters cs-links" aria-label="Browse by system">{chips()}</div>
        <div class="case-grid">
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
    crumbs = [("Home", "/"), ("Services", "/#services"), (s["nav"], f'/services/{s["slug"]}/')]
    related = [c for c in CASES if s["slug"] in c["services"]]
    subnav = f'''
        <div class="subnav"><a href="#benefits">Benefits</a><a href="#skills">Skills</a><a href="#case-studies">Case studies ({len(related)})</a></div>'''
    benefits = "".join(f'\n            <li>{icon("check")}<span>{e(b)}</span></li>' for b in s["benefits"])
    skills = "".join(
        f'''\n          <article class="skill" data-d="{SKILLS[k]["d"]}"><span class="ico">{icon(SKILLS[k]["ico"])}</span><div><h3>{e(SKILLS[k]["title"])}</h3><p>{e(SKILLS[k]["text"])}</p><ul class="tags">{"".join(f"<li>{e(t)}</li>" for t in SKILLS[k]["tags"])}</ul></div></article>'''
        for k in s["skills"])
    service_ld = {"@context": "https://schema.org", "@type": "Service", "name": s["title"], "description": s["meta"],
                  "areaServed": "GB", "url": f'{SITE}/services/{s["slug"]}/',
                  "provider": {"@type": "ProfessionalService", "name": "TechTonicFlow", "url": SITE + "/"}}
    body = hero(s["title"], s["h1"], s["lede"], crumbs, s["d"], subnav) + f'''    <section id="benefits" class="svc-sec" data-d="{s["d"]}">
      <div class="wrap">
        <h2>What you get</h2>
        <ul class="benefits">{benefits}
        </ul>
      </div>
    </section>
    <section id="skills" class="svc-sec">
      <div class="wrap">
        <h2>Skills</h2>
        <div class="skill-grid">{skills}
        </div>
      </div>
    </section>
    <section id="case-studies" class="svc-sec">
      <div class="wrap">
        <h2>Case studies</h2>
        <div class="case-grid">
{chr(10).join(case_card(c) for c in related)}
        </div>
        <p class="svc-more"><a href="/case-studies/">See all {len(CASES)} case studies</a></p>
        <div class="filters cs-links" aria-label="Other systems">{chips(s)}</div>
      </div>
    </section>
    <script type="application/ld+json">{json.dumps(service_ld)}</script>
'''
    write(f'/services/{s["slug"]}/', page(f'/services/{s["slug"]}/', f'{s["title"]} · TechTonicFlow', s["meta"], body, crumbs))

# Homepage: system tiles and lifecycle are generated between markers; asset URLs are cache-busted.
h = index_html
h = re.sub(r'    <!-- tiles:start -->.*?<!-- tiles:end -->\n', lambda m: "    <!-- tiles:start -->\n" + tiles_section() + "    <!-- tiles:end -->\n", h, flags=re.S)
h = re.sub(r'    <!-- lifecycle:start -->.*?<!-- lifecycle:end -->\n', lambda m: "    <!-- lifecycle:start -->\n" + lifecycle_section() + "    <!-- lifecycle:end -->\n", h, flags=re.S)
h = re.sub(r'/assets/site\.css(\?v=\w+)?"', f'/assets/site.css?v={CSS_V}"', h)
h = re.sub(r'/assets/site\.js(\?v=\w+)?"', f'/assets/site.js?v={JS_V}"', h)
index_path.write_text(h, encoding="utf-8")

# Sitemap
urls = ["/", "/case-studies/"] + [f'/services/{s["slug"]}/' for s in SERVICES]
(PUBLIC / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>2026-11-29</lastmod>\n  </url>\n" for u in urls) +
    "</urlset>\n", encoding="utf-8")
print("built", len(urls), "pages")
