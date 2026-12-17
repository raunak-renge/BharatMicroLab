#!/usr/bin/env python3
"""Build Bharat Micro Lab pages from shared partials.

- Rewrites the header and footer regions in index.html (between the
  <!-- header:start --> / <!-- header:end --> and footer markers).
- Generates every service page under services/<slug>/index.html.
- Writes sitemap.xml.

Run from the repository root:  python3 scripts/build.py
"""
from __future__ import annotations

import json
import re
from urllib.parse import quote
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.bharatmicrolab.com"
VERSION = "20261217b"
EMAIL = "mmrenge@gmail.com"
PHONE_DISPLAY = "+91 94032 11305"
PHONE_TEL = "+919403211305"
WHATSAPP = "https://wa.me/919403211305"
SCHOLAR = "https://scholar.google.com/citations?user=Xe5FeSQAAAAJ&hl=en"

ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
CHECK = '<span class="check-dot" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></span>'
WA_PATH = "M12 2a9.9 9.9 0 0 0-8.44 15.35L2 22l4.88-1.52A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.18-1.14l-.3-.18-2.9.9.95-2.76-.19-.29a8.2 8.2 0 1 1 6.62 3.47zm4.39-5.6c-.24-.12-1.42-.7-1.64-.78s-.38-.12-.54.12-.61.77-.75.93-.28.18-.52.06a6.69 6.69 0 0 1-2-1.23 7.42 7.42 0 0 1-1.37-1.7c-.15-.25 0-.38.11-.5s.25-.29.37-.43a1.64 1.64 0 0 0 .25-.42.45.45 0 0 0 0-.43c0-.12-.54-1.3-.75-1.78s-.4-.41-.54-.42h-.45a.86.86 0 0 0-.62.29 2.58 2.58 0 0 0-.81 1.9 4.48 4.48 0 0 0 1 2.36 10.29 10.29 0 0 0 3.94 3.5 13 13 0 0 0 1.31.48 3.16 3.16 0 0 0 1.45.09 2.37 2.37 0 0 0 1.55-1.09 1.93 1.93 0 0 0 .13-1.05c-.05-.11-.2-.17-.44-.29z"

ICONS = {
    "consulting": '<svg viewBox="0 0 32 32" aria-hidden="true"><rect x="4" y="9" width="24" height="16" rx="3"/><path d="M12 9V6.5A1.5 1.5 0 0 1 13.5 5h5A1.5 1.5 0 0 1 20 6.5V9"/><path d="M4 16h24"/><path d="M14 16v2h4v-2"/></svg>',
    "mentoring": '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M4 12l12-6 12 6-12 6z"/><path d="M9 14.5V21c0 1.7 3.1 3.5 7 3.5s7-1.8 7-3.5v-6.5"/><path d="M28 12v7"/></svg>',
    "training": '<svg viewBox="0 0 32 32" aria-hidden="true"><rect x="9" y="9" width="14" height="14" rx="2"/><path d="M13 9V5M19 9V5M13 27v-4M19 27v-4M9 13H5M9 19H5M27 13h-4M27 19h-4"/><path d="M13.5 16h5"/></svg>',
    "research": '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M3 22h4v-4h4v-4h4v-4h4v4h4v4h4v4h2"/><path d="M3 26h26" opacity=".5"/></svg>',
}

SERVICES = [
    {
        "slug": "industrial-consulting",
        "interest": "Industrial consulting",
        "icon": "consulting",
        "nav": "Industrial consulting",
        "title": "Industrial power-electronics consulting",
        "seo_title": "Power Electronics & Motor Drive Consulting in India | Bharat Micro Lab",
        "description": "Design reviews, DSP and microcontroller control, and field support for power converters, motor drives, EV chargers and solar-PV inverters, from Dr. Mohan Renge in Nagpur.",
        "card": "Design and consultancy for power converters, motor drives, solar-PV inverters and embedded-control systems, tailored to Indian industrial standards.",
        "tags": ["Motor drives", "PV inverters", "EV chargers", "DSP control"],
        "lead": "Partner with Dr. Renge to review architectures, de-risk control strategies and validate hardware-in-the-loop, from first feasibility study to field deployment.",
        "intro": [
            "Bharat Micro Lab supports companies, startups and SMEs that need DSP-based control expertise, microcontroller implementation and seamless system integration in power electronics.",
            "Engagements draw on two decades of research into multilevel inverters, common-mode voltage reduction and induction motor drives, applied to the constraints of real products and Indian operating conditions.",
        ],
        "involves": [
            ("Feasibility studies", "Topology and platform choices assessed before hardware is committed."),
            ("Design reviews", "Independent review of converter, control and firmware architecture."),
            ("Code audits", "Fixed- and floating-point control routines checked for timing and robustness."),
            ("Hardware-in-the-loop validation", "Control strategies proven against simulated plants before field trials."),
            ("Field-deployment support", "Diagnosis of failures in the field and fixes that reach production."),
            ("Grant and bid support", "Technical proposal writing for technology grants."),
        ],
        "applications": [
            "EV chargers, electric drives and UPS systems",
            "Solar-PV inverters and solar pump drives",
            "Induction and BLDC motor control",
            "Reactive power compensation and FACTS devices",
        ],
        "capabilities": [
            "Embedded control migration to advanced DSP and MCU platforms, including TI C2000, dsPIC33, NXP, ARM and Microchip",
            "Space-vector and sine-triangle PWM, field-oriented control and direct torque control",
            "Thermal, reliability and EMI/EMC compliance planning",
            "Solutions tailored to Indian industrial standards and demanding applications",
        ],
    },
    {
        "slug": "project-mentoring",
        "interest": "Academic mentoring",
        "icon": "mentoring",
        "nav": "Project mentoring & lab",
        "title": "Project mentoring & DSP-IC lab",
        "seo_title": "M.Tech, Ph.D. & Capstone Project Mentoring in Power Electronics | Bharat Micro Lab",
        "description": "Hands-on mentoring for capstone, M.Tech and Ph.D. projects in power electronics, motor drives and DSP control, with lab benches for prototyping and testing.",
        "card": "Structured guidance that moves capstone, M.Tech, Ph.D. and industry projects from simulation to validated hardware.",
        "tags": ["Capstone", "M.Tech & Ph.D.", "Industry pilots"],
        "lead": "Lab mentorship that pairs simulation-led design with rapid prototyping, for students, research scholars, startups and SMEs.",
        "intro": [
            "The DSP-IC lab pairs simulation-led design with rapid-prototyping benches covering DSP kits, FPGA boards, motor-drive rigs and PV emulators.",
            "Dr. Renge has supervised doctoral research at the research centre of Shri Ramdeobaba College of Engineering and Management, Nagpur, including a completed Ph.D. on modular multilevel converters for three-phase induction motor drives.",
        ],
        "involves": [
            ("Discovery and scope definition", "Agree the research question, deliverables and timeline."),
            ("Design reviews and simulations", "Iterate on topology and control in simulation first."),
            ("Hardware bring-up and testing", "Build, debug and measure on the lab benches."),
            ("Documentation and delivery", "Thesis chapters, reports and publication-ready results."),
        ],
        "involves_title": "How a project moves through the lab",
        "applications": [
            "Capstone projects",
            "M.Tech and Ph.D. dissertations",
            "Industry pilots for startups and SMEs",
            "Joint publication and patent planning for cutting-edge work",
        ],
        "applications_title": "Who it is for",
        "capabilities": [
            "DSP kits and FPGA boards for control implementation",
            "Motor-drive rigs for induction, BLDC and multi-phase machines",
            "PV emulators for solar converter development",
            "Support for industry-scale design and prototyping, from concept to working hardware",
        ],
        "capabilities_title": "Lab facilities",
    },
    {
        "slug": "training-workshops",
        "interest": "Corporate training",
        "icon": "training",
        "nav": "Courses & training",
        "title": "Courses & corporate training",
        "seo_title": "DSP Motor Control & Power Converter Training Courses | Bharat Micro Lab",
        "description": "Courses and corporate workshops on microcontroller programming, DSP-based motor control, inverter and power converter design, online or on-site.",
        "card": "Cohort courses and corporate workshops on microcontrollers, DSP motor control and power converter design, online or on-site.",
        "tags": ["Cohorts", "Corporate workshops", "Online or on-site"],
        "lead": "Immersive learning paths tailored to your team or thesis, with hands-on coding, hardware set-up and system testing.",
        "intro": [
            "Courses are built around live lab demonstrations rather than slides, so engineers leave able to configure peripherals, tune control loops and debug real hardware.",
            "Corporate sessions are tailored to the projects your team is working on now.",
        ],
        "courses": [
            ("Advanced microcontroller programming", "Hands-on sessions covering peripherals, real-time scheduling and communication stacks for industrial MCUs.", ["4-week cohort", "Live lab demos"]),
            ("DSP-based motor control", "Space-vector PWM, observers and FOC implementation on TI C2000 and NXP platforms, with hardware validation.", ["Bootcamp", "Design clinic"]),
            ("Power converter design studio", "Topology selection, magnetics, thermal modelling and digital control tuning for high-efficiency converters.", ["Project-led", "Hybrid delivery"]),
            ("Industry-oriented corporate training & workshops", "Short workshops for company engineers on DSP-based control, inverter design, motor drives and PV-inverter systems, tailored to live projects.", ["Online or on-site", "Flexible schedule"]),
        ],
        "applications": [
            "Firmware and control engineers moving to DSP-based platforms",
            "Drive and inverter teams that need a shared language for firmware, control and compliance",
            "Postgraduate students preparing for hardware-based dissertations",
        ],
        "applications_title": "Who it is for",
        "capabilities": [
            "Hands-on coding on industrial microcontroller and DSP platforms",
            "Hardware set-up and system testing during sessions",
            "Content adapted to your products and toolchain",
        ],
        "capabilities_title": "What every session includes",
    },
    {
        "slug": "research-collaboration",
        "interest": "Research collaboration",
        "icon": "research",
        "nav": "Research collaboration",
        "title": "Research collaboration",
        "seo_title": "Power Electronics Research Collaboration: Multilevel Inverters & Drives | Bharat Micro Lab",
        "description": "Collaborate with Dr. Mohan Renge on research in multilevel inverters, common-mode voltage reduction, induction motor drives, FACTS and solar power.",
        "card": "Joint research, publications and patents in multilevel inverters, motor drives, FACTS and solar power.",
        "tags": ["Multilevel inverters", "Motor drives", "FACTS", "Solar"],
        "lead": "Bridging scholarly insight with deployable technology, from research question to publication or patent.",
        "intro": [
            "Dr. Renge's research has appeared in IEEE Transactions on Power Electronics, IEEE Transactions on Industrial Electronics, IET Power Electronics and the Journal of Power Electronics, and has been cited more than a thousand times on Google Scholar.",
            "Collaborations can range from a single joint paper to multi-year doctoral programmes and patent filings.",
        ],
        "involves": [
            ("Multilevel inverters", "Diode-clamped and modular multilevel topologies and their modulation."),
            ("Common-mode voltage", "Modulation strategies that reduce common-mode voltage, dv/dt and shaft voltage in drives."),
            ("Motor drives", "Direct torque control, fault-tolerant multi-phase machines and pole-phase modulation."),
            ("FACTS and power flow", "Distributed series controllers for active power flow and fault-current limiting."),
            ("Solar power", "Single-stage drives for three-phase solar pumps and grid-tied inverters."),
            ("Embedded control", "Digital PWM generation on dsPIC33 microcontrollers."),
        ],
        "involves_title": "Research areas",
        "applications": [
            "Joint papers and conference submissions",
            "Doctoral and postgraduate research programmes",
            "Patent planning and filing support",
        ],
        "applications_title": "Ways to collaborate",
        "capabilities": [],
        "show_research": True,
    },
]

ILLUS = {
    "industrial-consulting": """<svg viewBox="0 0 480 320" role="img" aria-label="Three-phase inverter schematic feeding a motor">
<defs><linearGradient id="g1" x1="0" x2="1"><stop offset="0" stop-color="#1685c8"/><stop offset="1" stop-color="#16a6a1"/></linearGradient></defs>
<g fill="none" stroke="#142b45" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
<path d="M60 50v220M60 50h300M60 270h300"/>
<g><path d="M140 50v40M140 230v40M140 90l-12 14v24l12 14M140 142v46"/><path d="M128 150h-14"/></g>
<g><path d="M220 50v40M220 230v40M220 90l-12 14v24l12 14M220 142v46"/><path d="M208 150h-14"/></g>
<g><path d="M300 50v40M300 230v40M300 90l-12 14v24l12 14M300 142v46"/><path d="M288 150h-14"/></g>
<path d="M140 160h260M220 180h180M300 200h100" stroke="url(#g1)" stroke-width="2.5"/>
<circle cx="420" cy="180" r="34" stroke="url(#g1)" stroke-width="2.5"/>
<path d="M408 192v-24l12 14 12-14v24" stroke-width="2.2"/>
<path d="M40 70v30M32 85h16M36 230h8" />
</g>
<text x="34" y="62" font-family="Plus Jakarta Sans, sans-serif" font-size="12" fill="#64748b">DC</text>
<g fill="#1685c8"><circle cx="140" cy="160" r="4"/><circle cx="220" cy="180" r="4"/><circle cx="300" cy="200" r="4"/></g>
</svg>""",
    "project-mentoring": """<svg viewBox="0 0 480 320" role="img" aria-label="Signal chain from simulation through DSP and gate driver to the power stage and motor">
<g font-family="Plus Jakarta Sans, sans-serif" font-size="13" font-weight="600" fill="#142b45" text-anchor="middle">
<g fill="none" stroke="#e2e8f0" stroke-width="1.5"><rect x="20" y="60" width="120" height="64" rx="14" fill="#f0f7fa"/><rect x="180" y="60" width="120" height="64" rx="14" fill="#f0f7fa"/><rect x="340" y="60" width="120" height="64" rx="14" fill="#f0f7fa"/><rect x="100" y="196" width="120" height="64" rx="14" fill="#f0f7fa"/><rect x="260" y="196" width="120" height="64" rx="14" fill="#f0f7fa"/></g>
<text x="80" y="97">Simulation</text><text x="240" y="97">DSP / MCU</text><text x="400" y="97">Gate driver</text><text x="160" y="233">Power stage</text><text x="320" y="233">Motor / PV</text>
</g>
<g fill="none" stroke="#1685c8" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M140 92h40M300 92h40"/><path d="M400 124v36H160v36"/><path d="M220 228h40"/><path d="M320 260v30H80v-166" stroke="#16a6a1" stroke-dasharray="5 6"/></g>
<text x="200" y="306" font-family="Plus Jakarta Sans, sans-serif" font-size="12" fill="#64748b" text-anchor="middle">measured feedback</text>
</svg>""",
    "training-workshops": """<svg viewBox="0 0 480 320" role="img" aria-label="Microcontroller with control code and its PWM output">
<g fill="none" stroke="#142b45" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
<rect x="40" y="80" width="150" height="150" rx="16" fill="#f0f7fa" stroke="#1685c8"/>
<path d="M70 80V60M100 80V60M130 80V60M160 80V60M70 250v-20M100 250v-20M130 250v-20M160 250v-20M40 110H20M40 150H20M40 190H20M190 110h20M190 150h20M190 190h20"/>
</g>
<text x="115" y="160" text-anchor="middle" font-family="Plus Jakarta Sans, sans-serif" font-size="15" font-weight="700" fill="#142b45">MCU</text>
<g font-family="ui-monospace, Menlo, monospace" font-size="12" fill="#475569">
<rect x="250" y="70" width="200" height="110" rx="12" fill="#f8fafc" stroke="#e2e8f0"/>
<text x="266" y="98"><tspan fill="#1685c8">duty</tspan> = m * sin(wt);</text>
<text x="266" y="122"><tspan fill="#1685c8">cmp</tspan> = duty * PRD;</text>
<text x="266" y="146">EPWM1.CMPA = <tspan fill="#16a6a1">cmp</tspan>;</text>
</g>
<path d="M250 250h20v-30h14v30h26v-30h22v30h30v-30h22v30h26v-30h14v30h26" fill="none" stroke="#16a6a1" stroke-width="2.5" stroke-linejoin="round"/>
<path d="M210 150h40" stroke="#1685c8" stroke-width="2" stroke-dasharray="4 5"/>
</svg>""",
    "research-collaboration": """<svg viewBox="0 0 480 320" role="img" aria-label="Five-level stepped inverter output approximating a sine wave">
<g stroke="#e2e8f0" stroke-width="1"><path d="M30 40h420M30 100h420M30 160h420M30 220h420M30 280h420"/></g>
<path d="M30 160 C 90 30, 150 30, 240 160 S 390 290, 450 160" fill="none" stroke="#1685c8" stroke-width="2.5" opacity=".55"/>
<path d="M30 160h12v-60h28v-60h70v60h28v60h24v60h28v60h70v-60h28v-60h24v-60h28v-60h52" fill="none" stroke="#16a6a1" stroke-width="2.6" stroke-linejoin="round"/>
<g font-family="Plus Jakarta Sans, sans-serif" font-size="12" fill="#64748b"><text x="458" y="44">+2</text><text x="458" y="104">+1</text><text x="458" y="164">0</text><text x="458" y="224">-1</text><text x="458" y="284">-2</text></g>
</svg>""",
}

PUBLICATIONS = [
    ("Five-level diode clamped inverter to eliminate common mode voltage and reduce dv/dt in medium voltage rating induction motor drives", "M. M. Renge, H. M. Suryawanshi", "IEEE Transactions on Power Electronics", "2008", 303),
    ("Three-dimensional space-vector modulation to reduce common-mode voltage for multilevel inverter", "M. M. Renge, H. M. Suryawanshi", "IEEE Transactions on Industrial Electronics", "2009", 135),
    ("Multilevel inverter to reduce common mode voltage in AC motor drives using SPWM technique", "M. M. Renge, H. M. Suryawanshi", "Journal of Power Electronics", "2011", 72),
    ("Effects of switching frequency and motor speed on common mode voltage, common mode current and shaft voltage in PWM inverter-fed induction motors", "T. G. Arora, M. M. Renge, M. V. Aware", "IEEE ICIEA", "2017", 55),
    ("Closed-loop hybrid direct torque control for medium voltage induction motor drive for performance improvement", "U. K. V. Patil, H. M. Suryawanshi, M. M. Renge", "IET Power Electronics", "2014", 51),
    ("Reactive power compensation using induction motor driven by nine switch AC-DC-AC converter", "C. N. Jibhakate, M. A. Chaudhari, M. M. Renge", "IEEE Access", "2017", 39),
]

PATENTS = [
    ("Remote condition monitoring system for distribution transformer", "With G. C. Jaiswal. Application 3749/MUM/2014", "granted"),
    ("Reactive power compensation using induction motor drive", "With M. A. Chaudhari and C. Jibhakate. Application 201721000392", "published"),
    ("Single stage drive for 3-phase solar pump", "With S. P. Muley and R. V. Adle", "published"),
]


# ---------------------------------------------------------------- partials

def header(current: str = "") -> str:
    def link(href: str, label: str, key: str) -> str:
        cur = ' aria-current="page"' if key == current else ""
        return f'<a href="{href}"{cur}>{label}</a>'

    return f"""<!-- header:start -->
    <a class="skip-link" href="#main">Skip to content</a>
    <header class="site-header">
        <div class="container header-row">
            <a class="logo" href="/" aria-label="Bharat Micro Lab home">
                <img src="/assets/img/bharat-logo-192.png" alt="" width="46" height="46">
                <span class="logo-text">
                    <span class="logo-name">Bharat Micro Lab</span>
                    <span class="logo-sub">Dr. Mohan Renge</span>
                </span>
            </a>
            <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">
                <span class="sr-only">Menu</span>
                <span class="nav-toggle-bars" aria-hidden="true"></span>
            </button>
            <nav class="site-nav" id="site-nav" aria-label="Main">
                {link("/#services", "Services", "services")}
                {link("/#about", "About", "about")}
                {link("/#research", "Research", "research")}
                {link("/#process", "How it works", "process")}
                <a class="nav-cta" href="/#contact">Send an enquiry</a>
            </nav>
        </div>
    </header>
    <!-- header:end -->"""


def footer() -> str:
    svc_links = "\n".join(
        f'                        <li><a href="/services/{s["slug"]}/">{escape(s["nav"])}</a></li>' for s in SERVICES
    )
    return f"""<!-- footer:start -->
    <footer class="site-footer">
        <div class="container">
            <div class="footer-grid">
                <div class="footer-brand">
                    <a class="logo" href="/" aria-label="Bharat Micro Lab home">
                        <img src="/assets/img/bharat-logo-192.png" alt="" width="46" height="46" loading="lazy">
                        <span class="logo-text"><span class="logo-name">Bharat Micro Lab</span><span class="logo-sub">Dr. Mohan Renge</span></span>
                    </a>
                    <p>Mentoring, research guidance and industrial consulting in power electronics, electric drives and DSP-based control.</p>
                </div>
                <div class="footer-col">
                    <h2>Services</h2>
                    <ul>
{svc_links}
                    </ul>
                </div>
                <div class="footer-col">
                    <h2>Explore</h2>
                    <ul>
                        <li><a href="/#about">About Dr. Renge</a></li>
                        <li><a href="/#research">Research &amp; patents</a></li>
                        <li><a href="/#process">How it works</a></li>
                        <li><a href="{SCHOLAR}" target="_blank" rel="noopener">Google Scholar profile</a></li>
                    </ul>
                </div>
                <div class="footer-col">
                    <h2>Contact</h2>
                    <ul>
                        <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
                        <li><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></li>
                        <li><a href="{WHATSAPP}" target="_blank" rel="noopener">Chat on WhatsApp</a></li>
                        <li>Nagpur and Pune, India</li>
                    </ul>
                </div>
            </div>
            <div class="footer-bottom">
                <p>© <span data-current-year>2026</span> BharatMicroLab.com. All rights reserved.</p>
                <p>Replies usually within two business days.</p>
            </div>
        </div>
    </footer>

    <div class="wa-bubble" id="wa-bubble" role="dialog" aria-labelledby="wa-bubble-title" hidden>
        <button class="wa-bubble-close" type="button" aria-label="Dismiss message">
            <svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>
        </button>
        <a class="wa-bubble-body" href="{WHATSAPP}?text={quote('Hello Dr. Renge, I would like to discuss a project.')}" target="_blank" rel="noopener">
            <span class="wa-bubble-head"><img src="/assets/img/bharat-logo-192.png" alt="" width="28" height="28"><span id="wa-bubble-title"><strong>Dr. Mohan Renge</strong><span>Bharat Micro Lab</span></span></span>
            <span class="wa-bubble-msg" aria-live="polite">Have a converter, drive or thesis question? Message Dr. Renge directly on WhatsApp.</span>
            <span class="wa-bubble-cta">Start a chat {ARROW}</span>
        </a>
    </div>
    <a class="whatsapp-float" href="{WHATSAPP}" target="_blank" rel="noopener" aria-label="Chat on WhatsApp">
        <span class="wa-badge" aria-hidden="true" hidden>1</span>
        <svg viewBox="0 0 24 24" width="28" height="28" aria-hidden="true"><path d="{WA_PATH}"/></svg>
    </a>
    <!-- footer:end -->"""


def head(title: str, description: str, path: str, jsonld: list[dict]) -> str:
    url = SITE + path
    ld = "\n".join(
        f'    <script type="application/ld+json">{json.dumps(obj, ensure_ascii=False)}</script>' for obj in jsonld
    )
    return f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{escape(title)}</title>
    <meta name="description" content="{escape(description)}">
    <link rel="canonical" href="{url}">
    <meta name="theme-color" content="#ffffff">
    <meta property="og:type" content="website">
    <meta property="og:site_name" content="Bharat Micro Lab">
    <meta property="og:title" content="{escape(title)}">
    <meta property="og:description" content="{escape(description)}">
    <meta property="og:url" content="{url}">
    <meta property="og:image" content="{SITE}/assets/img/bharat-logo.png">
    <meta name="twitter:card" content="summary">
    <link rel="icon" type="image/x-icon" href="/images/favicon.ico">
    <link rel="apple-touch-icon" href="/assets/img/bharat-logo-192.png">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400..800&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/assets/css/style.css?v={VERSION}">
    <script>document.documentElement.classList.add('js');</script>
{ld}
</head>"""


# ---------------------------------------------------------------- service pages

def li_features(items) -> str:
    return "\n".join(
        f"                            <li>{CHECK}<span><strong>{escape(t)}</strong>{escape(d)}</span></li>" for t, d in items
    )


def li_plain(items) -> str:
    return "\n".join(f"                            <li>{escape(i)}</li>" for i in items)


def research_blocks() -> str:
    pubs = "\n".join(
        f"""                            <li>
                                <p class="pub-title">{escape(t)}</p>
                                <p class="pub-meta">{escape(a)}. <cite>{escape(v)}</cite>, {y}.</p>
                                <div class="pub-bar"><span class="bar"><i style="--v: {round(c / 303 * 100, 1)}"></i></span><b>{c} cites</b></div>
                            </li>""" for t, a, v, y, c in PUBLICATIONS
    )
    pats = "\n".join(
        f"""                            <li><span class="status {s}">{s.capitalize()}</span><span class="p-title">{escape(t)}</span><span class="p-meta">{escape(m)}</span></li>"""
        for t, m, s in PATENTS
    )
    return pubs, pats


def service_page(s: dict) -> str:
    path = f"/services/{s['slug']}/"
    jsonld = [
        {
            "@context": "https://schema.org",
            "@type": "Service",
            "name": s["title"],
            "description": s["description"],
            "url": SITE + path,
            "areaServed": "IN",
            "provider": {"@type": "ProfessionalService", "name": "Bharat Micro Lab", "url": SITE + "/"},
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "Services", "item": SITE + "/#services"},
                {"@type": "ListItem", "position": 3, "name": s["title"], "item": SITE + path},
            ],
        },
    ]
    enquire = f"/?interest={s['slug']}#contact"
    intro = "\n".join(f"                        <p>{escape(p)}</p>" for p in s["intro"])

    blocks = [f"""                    <div class="detail-block reveal">
                        <h2>About this service</h2>
{intro}
                    </div>"""]

    if s.get("involves"):
        blocks.append(f"""                    <div class="detail-block reveal">
                        <h2>{escape(s.get("involves_title", "What it involves"))}</h2>
                        <ul class="feature-list">
{li_features(s["involves"])}
                        </ul>
                    </div>""")

    if s.get("courses"):
        cards = "\n".join(
            f"""                            <article class="course-card">
                                <h3>{escape(t)}</h3>
                                <p>{escape(d)}</p>
                                <ul class="tags">{"".join(f"<li>{escape(x)}</li>" for x in tags)}</ul>
                            </article>""" for t, d, tags in s["courses"]
        )
        blocks.append(f"""                    <div class="detail-block reveal">
                        <h2>Courses and workshops</h2>
                        <div class="course-cards">
{cards}
                        </div>
                    </div>""")

    if s.get("applications"):
        blocks.append(f"""                    <div class="detail-block reveal">
                        <h2>{escape(s.get("applications_title", "Practical applications"))}</h2>
                        <ul class="plain-list">
{li_plain(s["applications"])}
                        </ul>
                    </div>""")

    if s.get("capabilities"):
        blocks.append(f"""                    <div class="detail-block reveal">
                        <h2>{escape(s.get("capabilities_title", "Capabilities"))}</h2>
                        <ul class="plain-list">
{li_plain(s["capabilities"])}
                        </ul>
                    </div>""")

    if s.get("show_research"):
        pubs, pats = research_blocks()
        blocks.append(f"""                    <div class="detail-block reveal">
                        <h2>Most-cited publications</h2>
                        <div class="panel">
                            <ul class="pub-list reveal">
{pubs}
                            </ul>
                        </div>
                    </div>
                    <div class="detail-block reveal">
                        <h2>Patents</h2>
                        <div class="panel">
                            <ul class="patent-list">
{pats}
                            </ul>
                        </div>
                    </div>""")

    others = "\n".join(
        f'                            <li><a href="/services/{o["slug"]}/">{escape(o["nav"])}</a></li>' for o in SERVICES if o is not s
    )

    body = f"""
<body>
    {header("services")}

    <main id="main">
        <section class="page-hero">
            <div class="container page-hero-grid">
                <div>
                    <nav class="breadcrumb" aria-label="Breadcrumb">
                        <ol>
                            <li><a href="/">Home</a></li>
                            <li><a href="/#services">Services</a></li>
                            <li aria-current="page">{escape(s["nav"])}</li>
                        </ol>
                    </nav>
                    <h1>{escape(s["title"])}</h1>
                    <p class="lead">{escape(s["lead"])}</p>
                    <div class="hero-cta">
                        <a class="btn btn-primary" href="{enquire}">Enquire about this service {ARROW}</a>
                        <a class="btn btn-secondary" href="{WHATSAPP}" target="_blank" rel="noopener">Chat on WhatsApp</a>
                    </div>
                </div>
                <figure class="page-illus">
                    {ILLUS[s["slug"]]}
                </figure>
            </div>
        </section>

        <section class="section">
            <div class="container detail-grid">
                <div>
{chr(10).join(blocks)}
                </div>
                <aside class="aside-card" aria-labelledby="aside-title">
                    <h2 id="aside-title">Discuss your project</h2>
                    <p>Share your goals, platform and timeline. Dr. Renge usually replies within two business days.</p>
                    <a class="btn btn-primary btn-full" href="{enquire}">Send an enquiry</a>
                    <a class="btn btn-secondary btn-full" href="mailto:{EMAIL}?subject={quote(s['interest'] + ' enquiry')}">Email directly</a>
                    <hr>
                    <div class="other">
                        <h3>Other services</h3>
                        <ul>
{others}
                        </ul>
                    </div>
                </aside>
            </div>
        </section>

        <section class="section bg-ivory bordered">
            <div class="container">
                <div class="cta-band reveal">
                    <div>
                        <h2>Ready to move from idea to working hardware?</h2>
                        <p>Tell us what you are building and where you are stuck.</p>
                    </div>
                    <div class="cta-actions">
                        <a class="btn btn-light" href="{enquire}">Send an enquiry</a>
                        <a class="btn btn-outline-light" href="tel:{PHONE_TEL}">Call {PHONE_DISPLAY}</a>
                    </div>
                </div>
            </div>
        </section>
    </main>

    {footer()}

    <script src="/assets/js/main.js?v={VERSION}" defer></script>
</body>
</html>
"""
    return head(s["seo_title"], s["description"], path, jsonld) + body


# ---------------------------------------------------------------- index.html partial refresh

def service_card(s: dict) -> str:
    tags = "".join(f"<li>{escape(t)}</li>" for t in s["tags"])
    return f"""                    <a class="service-card reveal" href="/services/{s['slug']}/">
                        <span class="svc-icon">{ICONS[s['icon']]}</span>
                        <h3>{escape(s['title'])}</h3>
                        <p>{escape(s['card'])}</p>
                        <ul class="tags">{tags}</ul>
                        <span class="link-arrow">Explore the service {ARROW}</span>
                    </a>"""


def refresh_index() -> None:
    p = ROOT / "index.html"
    html = p.read_text(encoding="utf-8")
    html = re.sub(r"<!-- header:start -->.*?<!-- header:end -->", lambda _: header().strip(), html, flags=re.S)
    html = re.sub(r"<!-- footer:start -->.*?<!-- footer:end -->", lambda _: footer().strip(), html, flags=re.S)
    pubs, pats = research_blocks()
    cards = "\n".join(service_card(s) for s in SERVICES)
    for name, content in (("pubs", pubs), ("patents", pats), ("services", cards)):
        html = re.sub(rf"<!-- {name}:start -->.*?<!-- {name}:end -->", lambda _: f"<!-- {name}:start -->\n{content}\n<!-- {name}:end -->", html, flags=re.S)
    html = re.sub(r"\?v=[0-9a-z]+", f"?v={VERSION}", html)
    p.write_text(html, encoding="utf-8")


def sitemap() -> None:
    urls = ["/"] + [f"/services/{s['slug']}/" for s in SERVICES]
    body = "\n".join(f"  <url><loc>{SITE}{u}</loc></url>" for u in urls)
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}\n</urlset>\n',
        encoding="utf-8",
    )


if __name__ == "__main__":
    for s in SERVICES:
        out = ROOT / "services" / s["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(service_page(s), encoding="utf-8")
    refresh_index()
    sitemap()
    print("built", len(SERVICES), "service pages, index partials and sitemap")
