"""Build the public GitHub Pages site from the checked-in content and assets."""
from html import escape
from pathlib import Path
from datetime import date
import json
import shutil
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
WORK = json.loads((ROOT / "research.json").read_text(encoding="utf-8"))
MEDIA = json.loads((ROOT / "media.json").read_text(encoding="utf-8"))
NEWS = json.loads((ROOT / "news.json").read_text(encoding="utf-8"))
SITE = "https://aman-sunesh.github.io"
SOCIAL_IMAGE = SITE + "/images/profile.jpg"
PROFILES = ["https://orcid.org/0009-0007-5654-1737", "https://github.com/Aman-Sunesh", "https://www.linkedin.com/in/aman-sunesh/"]
AREAS = [
    ("all", "All research"), ("perception", "Perception & localization"),
    ("navigation", "Autonomous navigation"), ("learning", "Learning & manipulation"),
    ("control", "Dynamics & control"), ("ml", "Efficient ML & modeling"), ("software", "Interactive software"),
]
GROUPS = [
    ("publication", "publications", "Publications and Research Papers", "Publications and research papers"),
    ("ongoing", "ongoing-research", "Ongoing Research", "Ongoing research"),
    ("engineering", "projects", "Selected Engineering and Software Projects", "Engineering and software projects"),
]
DESCRIPTION = "Aman Sunesh, undergraduate robotics researcher at NYU Abu Dhabi. Research on robotic perception, spatial representations, localization, navigation, and reliable autonomy."
# Update only when the homepage content or its metadata changes significantly.
HOME_LAST_MODIFIED = "2026-12-03"
RECENT_NEWS_COUNT = 6

def e(value):
    return escape(str(value), quote=True)

def layout(title, body, path="", description=DESCRIPTION, prefix=""):
    structured = json.dumps({
        "@context": "https://schema.org", "@type": "Person", "@id": SITE + "/#person", "name": "Aman Sunesh",
        "url": SITE + "/", "image": SOCIAL_IMAGE, "jobTitle": "Undergraduate Researcher",
        "affiliation": {"@type": "CollegeOrUniversity", "name": "New York University Abu Dhabi", "url": "https://nyuad.nyu.edu/"},
        "sameAs": PROFILES,
    }, ensure_ascii=False)
    return f'''<!doctype html>
<html lang="en" data-theme="dark">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="description" content="{e(description)}">
    <meta name="theme-color" content="#151e1a">
    <title>{e(title)}</title>
    <link rel="canonical" href="{SITE}/{e(path)}">
    <meta property="og:type" content="{'website' if path else 'profile'}">
    <meta property="og:site_name" content="Aman Sunesh">
    <meta property="og:title" content="{e(title)}">
    <meta property="og:description" content="{e(description)}">
    <meta property="og:url" content="{SITE}/{e(path)}">
    <meta property="og:image" content="{SOCIAL_IMAGE}">
    <meta property="og:image:type" content="image/jpeg">
    <meta property="og:image:width" content="723">
    <meta property="og:image:height" content="664">
    <meta property="og:image:alt" content="Portrait of Aman Sunesh">
    <meta name="twitter:card" content="summary">
    <meta name="twitter:title" content="{e(title)}">
    <meta name="twitter:description" content="{e(description)}">
    <meta name="twitter:image" content="{SOCIAL_IMAGE}">
    <meta name="twitter:image:alt" content="Portrait of Aman Sunesh">
    <link rel="icon" href="{prefix}images/favicon.ico">
    <script>
        try {{
            if (localStorage.getItem("aman-portfolio-theme") === "light") {{
                document.documentElement.dataset.theme = "light";
            }}
        }} catch {{}}
    </script>
    <link rel="stylesheet" href="{prefix}style.css">
    <script src="{prefix}script.js" defer></script>
    <script type="application/ld+json">{structured}</script>
</head>
<body>
    <a class="skip" href="#main">Skip to content</a>
    <header class="site-header">
        <div class="wrap site-bar">
            <a class="brand" href="/">Aman Sunesh</a>
            <nav aria-label="Primary">
                <a href="/#research">Research</a>
                <a href="/?type=publication#publications">Publications</a>
                <a href="/?type=engineering#projects">Projects</a>
                <a href="/#about">About</a>
                <a href="/#contact">Contact</a>
            </nav>
            <button class="theme-toggle js-control" type="button" id="theme-toggle">Light mode</button>
        </div>
    </header>
    {body}
    <footer class="wrap footer"><span>Aman Sunesh · Abu Dhabi, UAE</span><a href="#main">Back to top</a></footer>
    <dialog id="viewer" aria-labelledby="viewer-title">
        <div class="viewer-head"><h2 id="viewer-title">Research preview</h2><button type="button" id="viewer-close">Close</button></div>
        <div id="viewer-media"></div>
        <p id="viewer-caption"></p>
        <a id="viewer-full-figure" href="#" target="_blank" rel="noopener" hidden>Open full-size figure</a>
    </dialog>
</body>
</html>
'''

def authors(project):
    value = project.get("authors")
    if not value:
        return ""
    names = []
    for name in value.split(", "):
        equal = name.endswith("*")
        cleaned = name.rstrip("*")
        label = f"<strong>{e(cleaned)}</strong>" if cleaned == "Aman Sunesh" else e(cleaned)
        names.append(label + ('<sup aria-label="equal contribution">*</sup>' if equal else ""))
    note = '<span class="equal-note">* Equal contribution</span>' if "*" in value else ""
    return f'<p class="authors">{", ".join(names)} {note}</p>'

def statuses(project):
    additional = f'<span>{e(project["secondary"])}</span>' if project.get("secondary") else ""
    return f'<p class="status {project["type"]}"><span>{e(project["status"])}</span>{additional}</p>'

def work_title(project):
    title = e(project["title"])
    if project.get("short_label"):
        title = f'<span class="short-title">{e(project["short_label"])}</span> <span aria-hidden="true">·</span> {title}'
    return title

def metrics(project):
    entries = "".join(f'<li><strong>{e(value)}</strong><span>{e(label)}</span></li>' for value, label in project["metrics"])
    return f'<ul class="metrics" aria-label="Selected results">{entries}</ul>' if entries else ""

def links(project, prefix="", include_local=True):
    items = project["links"][:]
    if include_local and project.get("details"):
        items.insert(0, ("Project Details", f'{prefix}projects/{project["id"]}.html'))
    if not items:
        return ""
    return '<ul class="links">' + "".join(f'<li><a href="{e(href)}">{e(label)}</a></li>' for label, href in items) + '</ul>'

def preview(item, prefix="", autoload=True):
    alt = e(item["caption"])
    poster = e(prefix + item["poster"])
    title = e(item["label"])
    if item.get("video"):
        path = e(prefix + item["video"])
        motion = f'<video muted playsinline loop preload="none" data-src="{path}" aria-hidden="true"></video>' if autoload else ""
        return f'''<a class="media" href="{path}" data-preview="{path}" data-kind="video" data-title="{title}" data-caption="{alt}" aria-label="Open video: {title}">
            <span class="media-frame"><img src="{poster}" loading="lazy" decoding="async" width="800" height="450" alt="{alt}">{motion}</span>
            <span class="media-action" aria-hidden="true">Open video</span></a>'''
    full = e(prefix + item.get("figure", item["poster"]))
    return f'''<a class="media figure" href="{full}" data-preview="{full}" data-kind="figure" data-title="{title}" data-caption="{alt}" aria-label="Enlarge figure: {title}">
        <span class="media-frame"><img src="{poster}" loading="lazy" decoding="async" width="800" height="450" alt="{alt}"></span>
        <span class="media-action" aria-hidden="true">View figure</span></a>'''

def entry(project, category_anchor=""):
    asset = MEDIA.get(project["id"], [None])[0]
    if asset:
        media = preview(asset)
    else:
        media = '<p class="no-media">Preview unavailable</p>'
    href = f'projects/{project["id"]}.html'
    title = work_title(project)
    title = f'<a href="{href}">{title}</a>' if project.get("details") else title
    tags = "".join(f'<li>{e(tag)}</li>' for tag in project["tags"])
    anchor = f'<span class="work-anchor" id="{e(category_anchor)}" aria-hidden="true"></span>' if category_anchor else ""
    return f'''<article class="research-entry" id="{project["id"]}" data-areas="{' '.join(project["areas"])}" data-type="{project["type"]}">
    {anchor}<div>{media}<p class="caption">{e(asset["caption"]) if asset else ""}</p></div>
    <div class="entry-copy">{statuses(project)}<h3>{title}</h3>{authors(project)}
        {f'<p class="advisors">{e(project["advisors"])}</p>' if project.get("advisors") else ""}
        <p>{e(project["summary"])}</p>{metrics(project)}<ul class="tags" aria-label="Topics">{tags}</ul>{links(project)}
    </div></article>'''

def ordered_work():
    anchors = {kind: anchor for kind, anchor, _, _ in GROUPS}
    entries = "\n".join(entry(project, anchors.pop(project["type"], "")) for project in WORK)
    return f'<div class="research-group"><div class="entries">{entries}</div></div>'

def news_list(items):
    rows = []
    for item in items:
        published = date.fromisoformat(item["date"])
        label = f"{published:%b} {published.day}, {published.year}"
        source = ""
        if item.get("source"):
            label_text = item["source_label"]
            description = e(f'{item["name"]} {label_text.lower()}')
            source = f' <a class="news-source" href="{e(item["source"])}" aria-label="{description}">{e(label_text)}</a>'
        rows.append(f'''<li><time datetime="{e(item["date"])}">{e(label)}</time>
        <p><a href="projects/{e(item["project"])}.html">{e(item["name"])}</a> {e(item["announcement"])}{source}</p></li>''')
    return '<ul class="news-list">' + "\n".join(rows) + "</ul>"

def recent_news():
    ordered = sorted(NEWS, key=lambda item: item["date"], reverse=True)
    archive = ordered[RECENT_NEWS_COUNT:]
    older = f'<details class="news-archive"><summary>News archive</summary>{news_list(archive)}</details>' if archive else ""
    return f'''<section id="news" class="recent-news" aria-labelledby="news-title">
        <h2 id="news-title">Recent News</h2>
        <div>{news_list(ordered[:RECENT_NEWS_COUNT])}{older}</div>
    </section>'''

def home():
    area_buttons = "".join(f'<button type="button" data-area="{key}" aria-pressed="{str(key == "all").lower()}">{e(label)}</button>' for key, label in AREAS)
    types = '<option value="all">All work</option>' + "".join(f'<option value="{key}">{e(label)}</option>' for key, _, _, label in GROUPS)
    groups = ordered_work()
    return layout("Aman Sunesh | Robotics Research at NYU Abu Dhabi", f'''<main id="main" class="wrap">
        <section class="hero" aria-labelledby="name">
            <div class="intro">
                <div class="hero-identity">
                    <h1 id="name">Aman Sunesh</h1>
                    <p class="affiliation">Undergraduate Researcher · New York University Abu Dhabi</p>
                </div>
                <div class="hero-summary">
                    <p class="lead">Robotic perception, spatial representations, and reliable autonomy.</p>
                    <p class="bio">I study how robots construct and use representations of the world to localize, navigate, and make decisions under uncertainty. My research spans multimodal sensing, 3D scene understanding, and robot learning.</p>
                    <ul class="links hero-links"><li><a class="cv-link" href="cv/Aman_Sunesh_CV.pdf" download>Download CV (PDF)</a></li><li><a href="https://orcid.org/0009-0007-5654-1737">ORCID</a></li><li><a href="mailto:as18181@nyu.edu">Email</a></li><li><a href="https://github.com/Aman-Sunesh">GitHub</a></li><li><a href="https://www.linkedin.com/in/aman-sunesh/">LinkedIn</a></li></ul>
                </div>
            </div>
            <img class="portrait" src="images/portrait.webp" width="420" height="480" alt="Portrait of Aman Sunesh" fetchpriority="high">
        </section>
        {recent_news()}
        <section id="research" class="research" aria-labelledby="research-title">
            <div class="section-title"><h2 id="research-title">Selected work</h2><button class="text-button js-control" id="motion" type="button">Pause previews</button></div>
            <div class="filter-bar js-control" id="filters"><div class="topics" role="group" aria-label="Research area">{area_buttons}</div><label class="kind">Work type <select id="work-type">{types}</select></label></div>
            <p id="results" class="result-count" aria-live="polite"></p>
            <p id="empty" hidden>No work matches these filters. Try another research area or work type.</p>
            {groups}
        </section>
        <section id="about" class="about" aria-labelledby="about-title">
            <div class="section-title"><h2 id="about-title">About</h2></div>
            <section id="education" class="profile-section" aria-labelledby="education-title">
                <h3 id="education-title">Education</h3>
                <ul class="profile-list education-list">
                    <li>
                        <div class="profile-row"><h4>New York University Abu Dhabi</h4><p class="profile-gpa">GPA <strong>3.988</strong> / 4.000</p></div>
                        <p>B.S. Computer Engineering · Minor in Applied Mathematics</p>
                        <p class="profile-date">Expected May 2027</p>
                        <p class="profile-note">Selected coursework · Space Robotics, Control Systems Engineering, Embedded Systems, Applied Machine Learning, Data Structures &amp; Algorithms, and Mathematical Modeling.</p>
                    </li>
                    <li>
                        <div class="profile-row"><h4>NYU Tandon School of Engineering</h4><p class="profile-gpa">GPA <strong>4.000</strong> / 4.000</p></div>
                        <p>Undergraduate study away</p>
                        <p class="profile-date">Aug 2025–May 2026</p>
                        <p class="profile-note">Selected coursework · Robot Vision, Robotic Locomotion &amp; Manipulation, Probabilistic Time Series Analysis, Efficient AI &amp; Hardware Accelerator Design, and Artificial Intelligence.</p>
                    </li>
                </ul>
            </section>
            <section class="profile-section" aria-labelledby="experience-title">
                <h3 id="experience-title">Research Experience</h3>
                <ol class="profile-list experience-list">
                    <li><div class="profile-row"><h4>AI4CE Lab, NYU</h4><p class="profile-date">Aug 2026–present</p></div><p><strong>Undergraduate researcher</strong> · <span class="profile-note">Chen Feng</span></p><p>Multisensor navigation, place recognition, and critical-event benchmarks.</p></li>
                    <li><div class="profile-row"><h4>NYU Abu Dhabi</h4><p class="profile-date">Aug 2026–present</p></div><p><strong>Senior capstone</strong> · <span class="profile-note">Advised by Yi Fang and Anthony Tzes</span></p><p>TITA navigation, visual SLAM, and Gaussian relocalization.</p></li>
                    <li><div class="profile-row"><h4><a href="https://nyuad-reach-lab.github.io/people/index.html">REACH Lab, NYU Abu Dhabi</a></h4><p class="profile-date">Sep–Oct 2026</p></div><p><strong>Student research assistant</strong> · <span class="profile-note">Fares Abu-Dakka</span></p><p>Cartesian movement primitives on Franka Research 3.</p></li>
                    <li><div class="profile-row"><h4>BiLAB, NYU Tandon</h4><p class="profile-date">Jun–Sep 2026</p></div><p><strong>Research assistant</strong> · <span class="profile-note">Semiha Ergan and mentor Shuo Zhang</span></p><p>Work-zone trajectory forecasting.</p></li>
                    <li><div class="profile-row"><h4>Dynamical Systems Lab, NYU CUSP</h4><p class="profile-date">Spring 2026</p></div><p><strong>Research assistant</strong></p><p>Geospatial migration and hazard analysis using Poisson gravity models.</p></li>
                    <li><div class="profile-row"><h4>Center for Quantum and Topological Systems, NYU Abu Dhabi</h4><p class="profile-date">Sep 2024–Sep 2025</p></div><p><strong>Student research assistant</strong> · <span class="profile-note">Asif Equbal</span></p><p>NV-center diamond spectroscopy and experiment software.</p></li>
                </ol>
            </section>
            <div class="profile-section profile-service">
                <section id="teaching" aria-labelledby="teaching-title">
                    <h3 id="teaching-title">Teaching, Mentoring, and Leadership</h3>
                    <ul class="profile-list">
                        <li><h4>Peer tutor</h4><p class="profile-date">Aug 2024–present</p><p>Over 300 hours of undergraduate tutoring in computer science, mathematics, and engineering through the NYUAD Academic Resource Center, NYU Tandon’s OASIS/TRIO Scholars PASS program, and independent tutoring.</p></li>
                        <li><h4>Campus Spaces Committee Chair</h4><p class="profile-date">NYUAD Student Government · Aug 2024–May 2025</p><p>Led initiatives with campus departments on student facilities, connectivity, and sustainability.</p></li>
                        <li><h4>Engineering volunteer</h4><p class="profile-date">Urbz · Jan–May 2025</p><p>Mapped emergency routes in Dharavi’s Koliwada neighborhood using field surveys, GPS, and OpenStreetMap. Helped plan fire response and infrastructure improvements.</p></li>
                    </ul>
                </section>
                <section id="awards" aria-labelledby="awards-title">
                    <h3 id="awards-title">Honors and Awards</h3>
                    <ul class="profile-list">
                        <li><h4>Best Research Poster, first place</h4><p class="profile-note">NYUAD Summer Research Symposium · 2025</p></li>
                        <li><h4>iGEM Gold Medal</h4><p class="profile-note">Best Integrated Human Practices · 2025</p></li>
                        <li><h4>Undergraduate Summer Research Grant</h4><p class="profile-note">NYUAD · 2026</p></li>
                        <li><h4>Silver Honour</h4><p class="profile-note">International Youth Math Challenge · 2023</p></li>
                        <li><h4>Quantum Excellence badge</h4><p class="profile-note">IBM Qiskit Global Summer School · 2024</p></li>
                    </ul>
                </section>
            </div>
        </section>
        <section id="contact" class="contact"><h2>Contact</h2><p>For research and collaboration, email <a href="mailto:as18181@nyu.edu">as18181@nyu.edu</a>.</p></section>
    </main>''')

def wzdrive_results_table(caption, columns, rows, wide=False):
    heads = "".join(f'<th scope="col">{e(value)}</th>' for value in columns)
    body = "".join(f'<tr><th scope="row">{e(row[0])}</th>{"".join(f"<td>{e(value)}</td>" for value in row[1:])}</tr>' for row in rows)
    table_class = "results-table results-table-wide" if wide else "results-table"
    return f'''<h3 class="results-label">{e(caption)}</h3><div class="results-scroll" role="region" aria-label="{e(caption)}" tabindex="0">
        <table class="{table_class}" aria-label="{e(caption)}"><thead><tr>{heads}</tr></thead><tbody>{body}</tbody></table>
    </div>'''

def wzdrive_results():
    single = wzdrive_results_table("Single trajectory · Rule-based and time-series baselines",
        ("Model", "Inputs", "ADE (m)", "FDE (m)"), (("Stay", "Ego", "21.635", "42.053"),
        ("Constant velocity", "Ego", "7.237", "16.896"), ("LSTM", "Ego, controls, WZ", "2.988", "7.513"),
        ("Transformer", "Ego, controls, WZ", "2.876", "7.284"), ("GRU", "Ego, controls, WZ, lane", "2.860", "7.320")))
    multi = wzdrive_results_table("Six trajectories · With and without work-zone context",
        ("Model", "minADE₆ without WZ", "minFDE₆ without WZ", "minADE₆ with WZ", "minFDE₆ with WZ"), (
        ("PGP", "1.286", "2.749", "1.260", "2.742"), ("MTR", "1.317", "2.660", "1.299", "2.567"),
        ("Forecast-MAE", "1.373", "2.650", "1.264", "2.475"), ("LAFormer", "1.204", "2.662", "1.179", "2.550"),
        ("DeMo", "1.514", "2.436", "1.281", "2.462"), ("RouteFormer", "2.106", "4.023", "2.050", "3.847"),
        ("MM-GRU", "1.234", "2.682", "1.124", "2.242"), ("WZDrive", "—", "—", "1.094 ± 0.022", "2.115 ± 0.082")), wide=True)
    return f'''<section class="research-block" id="dataset" aria-labelledby="dataset-title">
        <h2 id="dataset-title">Dataset at a glance</h2>
        <p>Drivers operated a human-in-the-loop simulator across six scenario conditions and three work-zone configurations.</p>
        {metrics({"metrics": [("33", "drivers"), ("1,183", "unique trajectories"), ("≈3.7 h", "trajectory coverage"), ("nuScenes-style", "scene and agent organization")]})}
        <p>Collected on the <a href="https://shuo9898-zs.github.io/duoroad/">DuoRoad</a> simulator.</p>
    </section>
    <section class="research-block" id="results" aria-labelledby="forecasting-results-title">
        <h2 id="forecasting-results-title">Forecasting results</h2>
        <p>The benchmark uses two seconds of observation to predict five seconds at 5 Hz. All errors are in meters, with lower values indicating better predictions.</p>
        {single}{multi}
        <p>WZ denotes work-zone context, including temporary geometry and static worker positions. WZDrive values are mean ± standard deviation across three seeds. The <a href="https://shuo9898-zs.github.io/wzdrive/#results">project results</a> document the protocols and reference baselines.</p>
    </section>'''

def project_page(project):
    assets = MEDIA.get(project["id"], [])
    primary = preview(assets[0], "../") if assets else ""
    caption = f'<figcaption class="caption">{e(assets[0]["caption"])}</figcaption>' if assets else ""
    extras = "".join(f'<figure>{preview(asset, "../", autoload=False)}<figcaption class="caption">{e(asset["caption"])}</figcaption></figure>'
                     for asset in assets[1:])
    details = "".join(f'<section><h2>{e(title)}</h2><p>{e(body)}</p></section>' for title, body in project["details"])
    demonstration = f'<figure class="primary-demo">{primary}{caption}</figure>'
    figures = metrics(project)
    if project["id"] == "wzdrive":
        demonstration = f'''<section class="research-block" id="demo" aria-labelledby="demo-title">
            <h2 id="demo-title">Demo</h2>{demonstration}
            <p><a href="https://shuo9898-zs.github.io/wzdrive/#demo">Watch the full 82-second demo</a></p>
        </section>'''
        figures = wzdrive_results()
    return layout(project["name"] + " | Aman Sunesh", f'''<main id="main" class="wrap project-page">
        <a class="back" href="/#{project["id"]}">Back to research</a>
        <div class="project-intro">{statuses(project)}<h1>{work_title(project)}</h1>{authors(project)}
        {f'<p class="advisors">{e(project["advisors"])}</p>' if project.get("advisors") else ""}
        <p class="bio">{e(project["summary"])}</p>{links(project, include_local=False)}</div>
        {demonstration}{figures}
        <div class="project-details">{details}</div>
        {f'<section class="supplement"><h2>Related demonstrations and figures</h2><div class="gallery-grid">{extras}</div></section>' if extras else ""}
    </main>''', f'projects/{project["id"]}.html', project["summary"], "../")

def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    cleaned = "\n".join(line.rstrip() for line in content.splitlines()) + "\n"
    path.write_text(cleaned, encoding="utf-8")

def build():
    public_assets = {
        ".nojekyll", "404.html", "googlee3893555eed0c2b1.html", "robots.txt", "script.js", "style.css",
        "images/favicon.ico", "images/portrait.webp", "images/profile.jpg", "cv/Aman_Sunesh_CV.pdf",
    }
    if set(MEDIA) != {project["id"] for project in WORK}:
        raise ValueError("Every research project must have a matching media entry.")
    for items in MEDIA.values():
        for asset in items:
            for field in ("poster", "video", "figure"):
                if field not in asset:
                    continue
                path = Path(asset[field])
                if path.parent != Path("media") or path.suffix not in {".webp", ".mp4"}:
                    raise ValueError(f"Invalid public media path {path}")
                public_assets.add(path.as_posix())

    output = ROOT / "_site"
    if output.is_symlink() or output.resolve() != output:
        raise ValueError("The _site directory must be inside this checkout.")
    if output.exists():
        shutil.rmtree(output)
    for name in sorted(public_assets):
        source = ROOT / name
        if not source.resolve().is_relative_to(ROOT):
            raise ValueError(f"Public asset is outside this checkout: {name}")
        destination = output / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)

    write(output / "index.html", home())
    sitemap = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    homepage = ET.SubElement(sitemap, "url")
    ET.SubElement(homepage, "loc").text = SITE + "/"
    ET.SubElement(homepage, "lastmod").text = date.fromisoformat(HOME_LAST_MODIFIED).isoformat()
    for project in WORK:
        if project.get("details"):
            path = f'projects/{project["id"]}.html'
            write(output / path, project_page(project))
            ET.SubElement(ET.SubElement(sitemap, "url"), "loc").text = SITE + "/" + path
    ET.indent(sitemap)
    ET.ElementTree(sitemap).write(output / "sitemap.xml", encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    build()
