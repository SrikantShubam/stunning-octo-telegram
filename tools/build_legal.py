"""Legal pages (legal/<slug>.html): one simple reading template for every policy.

Each policy is a dict in POLICIES: title, slug, summary and sections. A policy is built once it has sections. Facts the owner has not
confirmed stay in [square brackets].

    python tools/build_legal.py     (run after build_divisions.py, which writes the menu partial)
"""
import loader_bits
import os

from build_company import menu_header
from build_services import ROOT, TEL, TEL_LABEL, partial

OUT = os.path.join(ROOT, "legal")
CSS_V = "?v=4"
EMAIL = "contact@mmdai.in"
COMPANY = "MMD Anaalytics India Private Limited"
GRIEVANCE = ("[Grievance Officer name]", "[grievance email]")
UPDATED = "[date]"

PRIVACY = {
    "title": "Privacy Policy", "slug": "privacy-policy",
    "summary": "What personal information MMDAI collects, why we need it, who we share it with and how you can see, correct or delete it.",
    "sections": [
        ("who-we-are", "Who we are", f"""<p>This website and its services are run by {COMPANY} ("MMDAI", "we", "us"), CIN U19209JH2024PTC023313, with its office in Ranchi, Jharkhand. This policy applies to mmdai.in, our WhatsApp and phone lines, and every service we provide.</p>
<p>For the purposes of the Digital Personal Data Protection Act, 2023, MMDAI is the data fiduciary for the information you give us.</p>"""),
        ("what-we-collect", "What we collect", """<p>What we collect depends on what you ask us to do.</p>
<ul>
<li><strong>When you contact us:</strong> your name, phone number, email if you give it, and what you need help with.</li>
<li><strong>For tax, GST and company services:</strong> PAN, Aadhaar, addresses, bank details, financial statements and the business documents that filing requires.</li>
<li><strong>For demat, trading and investment services:</strong> the KYC details that SEBI rules require, including PAN, proof of address, bank details, income range and a photograph and signature.</li>
<li><strong>For coal supply:</strong> company details, GSTIN, delivery addresses and contact people.</li>
<li><strong>When you use the website:</strong> basic technical data such as browser type and pages visited. See the <a href="cookie-policy.html">Cookie Policy</a> for details.</li>
</ul>"""),
        ("how-we-use", "How we use it", """<p>We use your information to:</p>
<ul>
<li>reply to you and provide the service you asked for;</li>
<li>file returns, registrations and forms on your behalf with the right authority;</li>
<li>open and service accounts with our broking partner;</li>
<li>send invoices, reminders and updates about your work;</li>
<li>meet our legal duties, including record keeping and audits.</li>
</ul>
<p>We will not use it for anything unrelated without asking you first. You can opt out of promotional messages at any time.</p>"""),
        ("sharing", "Who we share it with", """<p>We never sell or rent your information. We share it only when a service needs it:</p>
<ul>
<li><strong>Government portals and authorities</strong> such as the Income Tax Department, GSTN and the Ministry of Corporate Affairs, when we file on your behalf.</li>
<li><strong>Bajaj Broking</strong>, as MMDAI is its authorised person, and the KYC registration agencies and depositories involved in opening your account.</li>
<li><strong>Service providers</strong> who help us run the business, such as cloud storage and messaging, under contracts that require them to protect it.</li>
<li><strong>Anyone the law requires</strong>, such as a regulator or court order.</li>
</ul>"""),
        ("security", "How we protect it", """<p>Access to client files is limited to the team members working on them. Documents are stored in [access-controlled cloud storage] and shared over encrypted channels. No method is perfectly secure, so if a breach affects your data we will tell you and the Data Protection Board as the law requires.</p>"""),
        ("retention", "How long we keep it", """<p>We keep your information while we are working for you, and after that only as long as tax, company and SEBI rules require [confirm retention periods]. When it is no longer needed, we delete it or make it anonymous.</p>"""),
        ("your-rights", "Your rights", """<p>You can ask us to:</p>
<ul>
<li>tell you what information we hold about you and how we use it;</li>
<li>correct or complete information that is wrong;</li>
<li>delete information we no longer need, unless the law requires us to keep it;</li>
<li>withdraw consent you gave earlier, which may mean we can no longer provide a service;</li>
<li>name someone to act for you if you are unable to.</li>
</ul>
<p>Write to the Grievance Officer below. We reply [within 30 days]. If you are not satisfied, you can complain to the Data Protection Board of India.</p>"""),
        ("children", "Children", """<p>Our services are for adults. If we need a minor's information, for example to open a minor's demat account, we collect it only with a parent's or guardian's consent.</p>"""),
        ("changes", "Changes to this policy", f"""<p>If we change this policy we will update the date at the top of this page. For significant changes we will tell existing clients by email or WhatsApp.</p>"""),
    ],
}

TERMS = {
    "title": "Terms of Use", "slug": "terms-of-use",
    "summary": "The rules for using mmdai.in: what the information here is for, your responsibilities, our liability and which law applies.",
    "sections": [
        ("agreement", "Using this website", f"""<p>This website is run by {COMPANY} ("MMDAI"). By using it you agree to these terms. If you do not agree, please do not use the site.</p>"""),
        ("information", "Information, not advice", """<p>Articles, guides, calculators and service pages are general information. They are not tax, legal or investment advice for your situation. Rules and rates change, so check with us or a qualified professional before you act on anything you read here.</p>
<p>Calculator results are estimates based on the figures you enter and are not a quote or a promise.</p>"""),
        ("services", "Our services", """<p>Each service is provided on the scope and fee we confirm to you in writing before work starts. Broking and demat accounts are opened with Bajaj Broking and are governed by its terms and the rules of SEBI and the exchanges. See <a href="service-disclosures.html">Service Disclosures</a> for the role MMDAI plays in each.</p>"""),
        ("your-use", "Your use of the site", """<p>You agree not to:</p>
<ul>
<li>give false information in our forms or pretend to be someone else;</li>
<li>try to break, overload or gain unauthorised access to the site;</li>
<li>copy or reuse our content for commercial purposes without written permission.</li>
</ul>"""),
        ("content", "Our content", """<p>The text, design, logos and images on this site belong to MMDAI or are used with permission. You may share links and quote short extracts with credit.</p>"""),
        ("links", "Links to other sites", """<p>We link to government portals, our partners and other sites for your convenience. We do not control them and are not responsible for their content or privacy practices.</p>"""),
        ("liability", "Limits of our liability", """<p>We work to keep this site accurate and available, but we do not guarantee that it is error-free or always online. As far as the law allows, MMDAI is not liable for losses arising from your use of the site's general information. Our responsibility for a service you buy is set out in the terms of that engagement.</p>"""),
        ("law", "Governing law", """<p>These terms are governed by the laws of India. Disputes are subject to the courts at Ranchi, Jharkhand [confirm].</p>"""),
        ("changes", "Changes to these terms", """<p>We may update these terms. The date at the top of this page shows when they last changed.</p>"""),
    ],
}

RISK = {
    "title": "Risk Disclosure", "slug": "risk-disclosure",
    "summary": "The risks of investing and trading through MMDAI, in plain words. Please read this before you invest.",
    "sections": [
        ("market-risk", "Investments carry market risk", """<p>Investments in the securities market are subject to market risks. Read all related documents carefully before investing. The value of shares, mutual funds and other investments can go down as well as up, and you may get back less than you put in.</p>
<p>Past performance does not indicate future returns. No one, including MMDAI, can guarantee returns.</p>"""),
        ("mutual-funds", "Mutual funds", """<p>Mutual fund investments are subject to market risks. Read all scheme-related documents carefully. Returns are not assured, NAVs change daily, and exit loads and taxes may apply when you redeem.</p>"""),
        ("derivatives", "Futures and options", """<p>Futures and options are leveraged: a small move in price can cause a large loss, and losses can exceed the margin you deposit. SEBI studies found that 9 out of 10 individual traders in equity futures and options made net losses. Trade only with money you can afford to lose and only if you understand how these products work.</p>"""),
        ("pms-aif", "PMS and AIFs", """<p>Portfolio management services and alternative investment funds are for experienced investors, have high minimum investments and may be hard to exit early. Read the disclosure document and agreement of the provider before investing.</p>"""),
        ("no-advice", "MMDAI does not give investment advice", """<p>MMDAI is not a SEBI Registered Investment Adviser. Information we share about products is to help you decide, not a recommendation for your situation. For personal advice, consult a SEBI Registered Investment Adviser.</p>"""),
        ("broker", "Your account is with Bajaj Broking", """<p>MMDAI is an authorised person of Bajaj Broking (NSE AP3054006333). Your trading and demat accounts, money and securities are held with Bajaj Broking and the depositories, not with MMDAI. Never transfer money or securities to MMDAI or to any team member's personal account.</p>"""),
        ("safety", "Protect yourself", """<ul>
<li>Keep your passwords, OTPs and PIN to yourself. We will never ask for them.</li>
<li>Check the contract notes and statements you receive from the broker and depository.</li>
<li>Do not trust anyone who promises fixed or guaranteed returns from the market.</li>
</ul>"""),
        ("coal", "Coal supply", """<p>Coal prices, quality and transport times depend on mines, rail and road conditions and government policy. Specifications and delivery terms are confirmed in each order.</p>"""),
    ],
}

DISCLOSURES = {
    "title": "Service Disclosures", "slug": "service-disclosures",
    "summary": "The role MMDAI plays in each service, who it works with, and how it is paid.",
    "sections": [
        ("company", "The company", f"""<p>{COMPANY}, CIN U19209JH2024PTC023313, GSTIN 20AASCM5515H1ZI. Office: 202, Sulakshana by Maurya Homes, Argora-Kathal More Road, Ranchi 835303, Jharkhand.</p>"""),
        ("broking", "Broking and demat", """<p>MMDAI is an authorised person of Bajaj Broking, registered with NSE as AP3054006333. Accounts are opened with Bajaj Broking [SEBI registration no.], which executes trades and holds your money and securities. MMDAI helps you open and use your account and receives a share of the brokerage that Bajaj Broking earns.</p>"""),
        ("mutual-funds", "Mutual funds", """<p>MMDAI is an AMFI-registered mutual fund distributor, ARN-163403, EUIN E667896. We earn a commission from the fund houses whose schemes you invest in through us, which is included in the expense ratio of regular plans. Direct plans, which you can buy from the fund house yourself, have no distributor commission and a lower expense ratio. Commission details for your investments are available on request.</p>"""),
        ("pms-aif", "PMS and AIFs", """<p>We introduce eligible investors to SEBI-registered portfolio managers and alternative investment funds. We may receive a fee from the provider for this [confirm arrangement]. The provider manages your money under its own agreement.</p>"""),
        ("no-advice", "No investment advice", """<p>MMDAI is not a SEBI Registered Investment Adviser and does not charge for investment advice. Where we share information about products, it is part of distribution, not advice.</p>"""),
        ("tax-company", "Tax, GST and company services", """<p>Returns and registrations are prepared by our team and reviewed by [a qualified chartered accountant, ICAI no.]. Statutory audits are carried out by an independent auditor. Government fees are paid to the government at actual cost.</p>"""),
        ("coal", "Coal trading", """<p>MMDAI buys and sells coal as a trader. Quality, quantity, price and delivery terms are set out in each purchase order and invoice.</p>"""),
        ("conflicts", "Conflicts of interest", """<p>Because we earn from some products we distribute, we tell you how we are paid before you invest. If you ask, we will show you alternatives, including direct plans.</p>"""),
    ],
}

COMPLAINTS = {
    "title": "Complaints and Grievances", "slug": "complaints",
    "summary": "How to raise a complaint with MMDAI, how quickly we respond, and where to go if you are not satisfied.",
    "sections": [
        ("step-1", "Tell us first", f"""<p>Most problems are fixed fastest by the person handling your work. Call <a href="{TEL}">{TEL_LABEL}</a> or write to <a href="mailto:{EMAIL}">{EMAIL}</a> with your name, phone number and what went wrong.</p>"""),
        ("step-2", "Escalate to the Grievance Officer", f"""<p>If you are not happy with the reply, write to our Grievance Officer, {GRIEVANCE[0]}, at <a href="mailto:{GRIEVANCE[1]}">{GRIEVANCE[1]}</a>. We acknowledge complaints [within 2 working days] and aim to resolve them [within 15 working days].</p>"""),
        ("broking", "Broking and demat complaints", """<p>For trading or demat accounts you can also complain directly to Bajaj Broking [grievance contact]. If you are still not satisfied, you can lodge a complaint on SEBI's SCORES portal (<a href="https://scores.sebi.gov.in" target="_blank" rel="noopener">scores.sebi.gov.in</a>) or with the exchange, and then use the Online Dispute Resolution portal (<a href="https://smartodr.in" target="_blank" rel="noopener">smartodr.in</a>).</p>"""),
        ("mutual-funds", "Mutual fund complaints", """<p>For mutual funds you can also contact the fund house or its registrar, and escalate to SEBI SCORES if the complaint is not resolved.</p>"""),
        ("other", "Other services", """<p>For tax, company, software and coal services, if we cannot resolve your complaint you may approach the consumer commission or other forum available under law.</p>"""),
        ("what-to-include", "What to include", """<ul>
<li>your name and phone number;</li>
<li>the service, and any account, order or invoice number;</li>
<li>what happened and what you would like us to do;</li>
<li>copies of any messages or documents that help.</li>
</ul>"""),
    ],
}

REFUND = {
    "title": "Refund and Cancellation", "slug": "refund-policy",
    "summary": "When you can cancel an MMDAI service, what is refunded, and how to ask for a refund on tax, company, software and other services.",
    "sections": [
        ("fees", "Service fees", """<p>The fee for each service is confirmed in writing before we start. Payment terms are set out in that confirmation.</p>"""),
        ("cancel", "Cancelling before work starts", """<p>If you cancel before we have started work, we refund the professional fee in full [confirm], less any payment gateway charges.</p>"""),
        ("in-progress", "Cancelling after work starts", """<p>Once work has started, we refund the part of the fee for work not yet done [confirm method]. Fees for work already completed or filed are not refundable.</p>"""),
        ("government", "Government and third-party fees", """<p>Government fees, stamp duty, filing fees and charges paid to third parties on your behalf cannot be refunded by MMDAI once paid.</p>"""),
        ("broking", "Broking and investments", """<p>Brokerage and account charges are set and collected by Bajaj Broking under its own policy. Mutual fund redemptions follow the scheme's rules, including any exit load.</p>"""),
        ("software", "Software and websites", """<p>For software and website projects, refunds follow the milestones in the project agreement. Work delivered and accepted at a milestone is not refundable.</p>"""),
        ("coal", "Coal orders", """<p>Cancellation, quality claims and returns for coal orders follow the terms of the purchase order.</p>"""),
        ("how", "How refunds are paid", """<p>Refunds are paid to the original payment method [within 7 working days] of approval. To request one, contact us with your invoice number.</p>"""),
    ],
}

COOKIES = {
    "title": "Cookie Policy", "slug": "cookie-policy",
    "summary": "The small files this website stores in your browser, and how to control them.",
    "sections": [
        ("what", "What cookies are", """<p>Cookies are small text files a website stores in your browser so it can remember things between pages or visits.</p>"""),
        ("ours", "What this site uses", """<ul>
<li><strong>Essential:</strong> to make forms and menus work. These do not track you.</li>
<li><strong>Analytics:</strong> [none at present; list the tool here if one is added] to count visits and see which pages are useful.</li>
<li><strong>Third-party content:</strong> the Google Map on our Contact page and links to WhatsApp, LinkedIn, Instagram and X may set their own cookies when you use them, under their own policies.</li>
</ul>
<p>We do not use cookies for advertising.</p>"""),
        ("control", "How to control cookies", """<p>You can block or delete cookies in your browser settings. The site will still work, though some embedded content such as the map may not load.</p>"""),
        ("more", "More information", """<p>See our <a href="privacy-policy.html">Privacy Policy</a> for how we handle personal information.</p>"""),
    ],
}

POLICIES = [PRIVACY, TERMS, RISK, DISCLOSURES, COMPLAINTS, REFUND, COOKIES]

def page(p, body):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{p["title"]} | MMDAI</title>
  <meta name="description" content="{p["summary"]}">
  <meta name="robots" content="noindex">
  <link rel="icon" href="../assets/img/favicon-64.png" type="image/png" sizes="64x64">
  <link rel="preload" href="../assets/fonts/geist.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="../css/styles.css?v=26">{loader_bits.HEAD}
  <link rel="stylesheet" href="../css/division.css?v=23">
  <link rel="stylesheet" href="../css/legal.css{CSS_V}">
</head>
<body class="dv">
{loader_bits.BODY}
  <a class="skip-link" href="#main">Skip to content</a>
{menu_header()}
  <main id="main">{body}
  </main>
{partial("footer.html")}
  <script src="../js/main.js?v=7" defer></script>
  <script src="../js/nav.js?v=8" defer></script>
</body>
</html>
'''


def policy_links(current):
    out = []
    for q in POLICIES:
        if q["slug"] == current:
            out.append(f'<span aria-current="page">{q["title"]}</span>')
        elif q.get("sections"):
            out.append(f'<a href="{q["slug"]}.html">{q["title"]}</a>')
        else:
            out.append(f'<span class="is-soon">{q["title"]}</span>')
    return "".join(out)


def legal_page(p):
    secs = "".join(f'<h2 id="{i}"><span>{n:02d}</span>{h}</h2>{html}' for n, (i, h, html) in enumerate(p["sections"], 1))
    name, mail = GRIEVANCE
    return f'''
  <article class="container lg">
    <nav class="dv-crumbs" aria-label="Breadcrumb"><a href="../index.html">Home</a><span>/</span><span>Legal</span><span>/</span><span aria-current="page">{p["title"]}</span></nav>
    <header class="lg-head">
      <p class="dv-label">Legal</p>
      <h1>{p["title"]}</h1>
      <p class="lg-sum">{p["summary"]}</p>
      <p class="lg-date">Last updated {UPDATED}</p>
    </header>
    {secs}
    <aside class="lg-contact">
      <p class="dv-label">Questions about this policy?</p>
      <p>Write to our Grievance Officer, {name}, at <a href="mailto:{mail}">{mail}</a> or call <a href="{TEL}">{TEL_LABEL}</a>.</p>
    </aside>
    <nav class="lg-policies" aria-label="Policies"><p class="dv-label">Other policies</p><div>{policy_links(p["slug"])}</div></nav>
  </article>'''


def main():
    os.makedirs(OUT, exist_ok=True)
    for p in POLICIES:
        if not p.get("sections"):
            continue
        with open(os.path.join(OUT, p["slug"] + ".html"), "w", encoding="utf-8", newline="\n") as f:
            f.write(page(p, legal_page(p)))
        print("wrote legal/" + p["slug"] + ".html")


if __name__ == "__main__":
    main()
