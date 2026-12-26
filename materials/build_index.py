"""Landing page."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from pagelib import *
style_css = "<style>" + (ROOT/"materials/landing.css").read_text() + "</style>"
G,Y,O,R = "#34D399","#FBBF24","#FB923C","#F87171"
S = [
 ("📟",O,"stretch","Set an alarm that finds real faults, notices silence, and lets people sleep.","From 42 calls in a week to 4, and all of them useful",["What patients feel","Bad for how long","Silence speaks"]),
 ("📦",Y,"core","Build one package, test it, approve it, and send exactly that one to the patients.","24 releases with a green test, and four that should not be live",["Same fingerprint","The release line","Two accounts"]),
 ("🐤",O,"stretch","Send a new version to a few patients first, and find out how many are enough.","Four releases: continue, wait or go back",["Four ways","How many","No way back"]),
 ("✋",O,"stretch","Read a change before it happens, and find what somebody changed by hand.","Stop the harmless-looking change that deletes a database",["Read it first","File and reality","Many accounts"]),
 ("🤖",O,"stretch","Write a repair that runs by itself, and teach it when to stop and call a person.","7 repairs in one night instead of 46",["Write it down","When to stop","Who starts it"]),
 ("🌙",R,"capstone","One Monday morning: a bad release, a blocked connection and lost bookings.","A 60-minute live incident with a report",["Harm first","Get data back","Who is blocked"]),
]
cards = "".join(f'''<a class="course-card" href="courses/{PAGES[i][0]}" style="--diff:{d}"><span class="cicon">{ic}</span><span class="cnum">Session {i+1} · {lv}</span><h3>{PAGES[i][1]}</h3><p>{p}</p><p><strong>Drill:</strong> {dr}.</p>{'<span class="meta"><span class="pill amber">▶ Start here</span></span>' if i==0 else ''}</a>
''' for i,(ic,d,lv,p,dr,_) in enumerate(S))
cards = cards.strip() + f'''
<a class="course-card" href="courses/{LAB[0]}" style="--diff:{R}"><span class="cicon">☁️</span><span class="cnum">AWS lab · after session 6</span><h3>Release a bad version</h3><p>Once on a busy morning and once on a quiet one. Count who sees it, and let a repair run by itself.</p><p><strong>You need:</strong> an AWS account, about 90 minutes and probably less than $1.</p><span class="meta"><span class="pill amber">☁️ real AWS</span></span></a>
'''
mm = {"title":"Run It and\nRelease It","centerColor":C["deep"],"sessions":[{"label":lab,"href":"courses/"+PAGES[i][0],"color":s[1],"concepts":[{"label":c,"href":"courses/"+PAGES[i][0]+f"#part-{k+1}"} for k,c in enumerate(s[5])]} for i,(s,lab) in enumerate(zip(S,["Wake me for\nthe right thing","Build it\nonce","Who sees the\nbad version?","Changed\nby hand","Repair\nitself","The night\nshift"]))]}
def path(name, ns, why):
    a = '<span class="parr">→</span>'.join(f'<a class="pstep" href="courses/{PAGES[n-1][0]}">{n}</a>' for n in ns)
    return f'<div class="path"><b>{name}</b>{a}<span style="font-size:.82rem;color:var(--muted)">{why}</span></div>'
desc = "Six sessions and one AWS lab: useful alarms, one tested package, careful releases, changes by hand, repairs that run by themselves, and a live incident. Practice for the AWS CloudOps and DevOps exams. Free, by Phoebe Fu."
html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<!-- social:start -->
<meta name="description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Learn with Phoebe">
<meta property="og:title" content="Run It and Release It on AWS with Phoebe">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{base}{SLUG}/">
<meta property="og:image" content="{base}{SLUG}/assets/og-cover.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<!-- social:end -->
<title>Run It and Release It on AWS with Phoebe</title>
<link rel="stylesheet" href="assets/style.css{V}">
{style_css}
</head>
<body>
<header class="masthead"><div class="wrap">
<div class="eyebrow">Learn with Phoebe · Running software on AWS</div>
<h1>Run It and <span class="accent">Release It</span> on AWS</h1>
<p class="sub">You release a bad version at 8:00. How many patients see it before it is gone? Practise changing a system that people use every day, and repairing it when it breaks anyway.</p>
<div class="stats-row"><div class="stat"><b data-count="6">6</b><span>sessions</span></div><div class="stat"><b data-count="6">6</b><span>Python drills</span></div><div class="stat"><b data-count="1">1</b><span>AWS lab</span></div><div class="stat"><b data-count="60">60</b><span>minute live incident</span></div></div>
</div></header>
<main class="wrap">
<section class="section"><div class="paths" style="margin-top:0"><h2>The six sessions 🎯</h2>
<p class="plede"><strong>Brackenhall Clinics</strong>, a constructed group of four clinics, takes bookings online, day and night. You look after the system. Each session takes 45 minutes: 15 of ideas, a 25-minute drill and a short quiz. The last drill is a live incident of one hour. You need basic Python. You need an AWS account only for the lab.</p></div>
<div class="course-grid">
{cards}</div>
<div class="diff-legend"><span><i style="background:{G}"></i>foundations</span><span><i style="background:{Y}"></i>core</span><span><i style="background:{O}"></i>stretch</span><span><i style="background:{R}"></i>capstone</span></div></section>
<section class="section"><div class="paths"><h2>Choose your path 🗺️</h2><p class="plede">New to this? Go in order. Short of time? Choose the row that fits.</p>
{path("🧭 The whole way",[1,2,3,4,5,6],"in order, with the AWS lab at the end")}
{path("📟 Too many calls at night",[1,5],"better alarms, then repairs that run alone")}
{path("🚀 Releases that scare people",[2,3,4],"one package, a few patients, a preview")}
{path("🎤 An interview next week",[3,4,6],"a release, a dangerous change, an incident")}
</div></section>
<section class="section"><div class="paths" style="margin-top:0"><h2>Your passport 🎫</h2><p class="plede">Answer all three quiz questions in a session to stamp it. Stamps are saved in this browser only.</p></div><div class="pp-strip"></div></section>
<section class="section"><div class="not-this"><h3>Looking for something else? 🧭</h3><table class="clean">
<tr><th>If you want to</th><th>Go here</th></tr>
<tr><td>Understand logs, alarms and accounts from the start</td><td>{lk("learn-aws-foundation-with-phoebe","AWS Foundation")}</td></tr>
<tr><td>Build small apps from Lambda, queues and tables</td><td>{lk("learn-aws-serverless-with-phoebe","Serverless and Event-Driven Apps")}</td></tr>
<tr><td>Plan for the loss of a whole zone or region</td><td>{lk("learn-aws-architect-with-phoebe","Architect for Failure")}</td></tr>
<tr><td>Describe systems in files with Terraform</td><td>{lk("learn-terraform-with-phoebe","Terraform")}</td></tr>
<tr><td>Set targets, and write repair guides for people</td><td>{lk("learn-data-reliability-with-phoebe","Data Reliability")}</td></tr></table></div></section>
<section class="section"><div class="paths" style="margin-top:0"><h2>What is real here 🧾</h2></div><table class="clean">
<tr><th>What</th><th>Status</th></tr>
<tr><td>AWS facts and prices</td><td><strong>Read on AWS's own pages</strong> on 25 December 2026. They change often</td></tr>
<tr><td>Brackenhall Clinics</td><td><strong>Constructed</strong> for teaching. No real clinic or patient, and nothing here is medical or legal advice</td></tr>
<tr><td>The numbers in the drills</td><td><strong>Really computed</strong> from that data. Every drill comes with tests and a worked answer</td></tr>
<tr><td>The AWS lab</td><td><strong>Not run on a real account yet.</strong> The programs were tested on a laptop, with a stand-in for AWS</td></tr>
<tr><td>The exams (SOA-C03 and DOP-C02)</td><td><strong>These sessions are not enough to pass.</strong> Security and networks are only touched here. Use AWS's exam guides and its official practice questions too. This is not a product of AWS</td></tr></table></section>
<section class="section mm-section"><h2>The knowledge map 🧠</h2><p class="mm-lede">Point at a session to highlight its ideas. Click any box to go there.</p><div class="mm-wrap"><div id="mindmap"></div></div></section>
<footer class="pagefoot"><span>{SLUG} · by Phoebe Fu</span><span>📚 <a href="{base}learn-with-phoebe/">Learn with Phoebe ↗</a></span></footer>
</main>
<script>window.MINDMAP_DATA = {json.dumps(mm)};</script>
<script src="assets/mindmap.js?v=1"></script>
<script src="assets/app.js{V}"></script>
</body>
</html>
'''
(ROOT/"index.html").write_text(html); print("index")
