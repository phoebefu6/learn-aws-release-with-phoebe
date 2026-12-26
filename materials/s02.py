"""Session 2: build one package, test that one, and send that one to the patients. CodePipeline, CodeBuild, two accounts."""
from pagelib import *
f1 = fig("sa", 330, "Above, the package is built twice, once for test and once for live, and a library changed in between. The tested package is f21a, the live one is e0e7. Below, it is built once, and the same package f21a goes to test, approval and live.",
 "the same code, built twice, is not the same package",
 R(150,60,130,60)+R(330,60,130,60,C["w50"])+R(510,60,130,60)+R(690,60,150,60,C["soft"])+A("sa","M284 90 L325 90")+A("sa","M464 90 L505 90",True)+A("sa","M644 90 L685 90")
 +R(150,206,130,60)+R(330,206,130,60,C["w50"])+R(510,206,130,60)+R(690,206,150,60,C["warm"])+A("sa","M284 236 L325 236")+A("sa","M464 236 L505 236")+A("sa","M644 236 L685 236"),
 T("saA",30,86,"TWO")+T("saA",30,104,"BUILDS")+T("saA",30,232,"ONE")+T("saA",30,250,"BUILD")
 +T("saH",166,86,"Build")+T("saS",166,106,"at 10:00")+T("saH",346,86,"Test")+T("saS",346,106,"package f21a")+T("saH",526,86,"Build again")+T("saS",526,106,"at 14:00")+T("saH",706,86,"Patients")+T("saS",706,106,"package e0e7")
 +T("saS",400,150,"At noon, the calendar library got a new version.")
 +T("saH",166,232,"Build")+T("saS",166,252,"at 10:00")+T("saH",346,232,"Test")+T("saS",346,252,"package f21a")+T("saH",526,232,"Approve")+T("saS",526,252,"package f21a")+T("saH",706,232,"Patients")+T("saS",706,252,"package f21a")
 +T("saS",30,310,"Test, approval and patients all have the same fingerprint."),13)
f2 = fig("sb", 300, "Three AWS accounts. The release line lives in the tools account, with a store for packages and a key. It enters the test account through one role, and the live account through another role, after a person approves.",
 "the release line has a door into each account, and people do not need one",
 R(30,70,250,170,C["t50"])+R(52,110,206,46)+R(52,174,206,46)+R(400,40,200,84,C["w50"])+R(400,180,200,84,C["soft"])+A("sb","M284 130 C330 120 350 90 395 84")+A("sb","M284 180 C330 190 350 214 395 220")+R(690,180,160,84)+A("sb","M686 222 L605 222"),
 T("sbA",46,96,"TOOLS ACCOUNT")+T("sbS",68,138,"Release line")+T("sbS",68,202,"Packages, locked with a key")+T("sbH",416,76,"Test account")+T("sbS",416,96,"a role for the release line")+T("sbH",416,216,"Live account")+T("sbS",416,236,"another role, few rights")+T("sbH",706,216,"A person")+T("sbS",706,236,"says yes first")
 +T("sbS",30,286,"Nobody has to sign in to the live account to release something."),27)
SPEC = '''version: 0.2
phases:
  install:
    commands:
      - pip install --require-hashes -r libraries.txt -t package/
  build:
    commands:
      - cp app/*.py package/
      - python -m unittest discover tests
      - sha256sum package/*.py > fingerprints.txt
artifacts:
  files:
    - "package/**/*"
    - fingerprints.txt'''
desc = "Session 2 of 6. Build one package, test it, and send exactly that one to live. A release line with CodePipeline and CodeBuild, approvals and separate AWS accounts. Ends with a 25-minute Python drill."
body = intro("Release R-114 of the booking app had passed every test. In the clinics, appointments after a change of the clock were one hour wrong. The team ran the tests again: all green. It took them two days to see that patients had another package than the one in the test.",
 "A check that compares what was built, tested, approved and released, and names every release where they do not match.")
body += part(1,"one package for test and live","Same code, other package",5,f'''<p class="lede">People say &quot;we tested version 114&quot;. But what goes to the clinics is a package: your code, plus libraries, plus settings. If you build it twice, you can get two different packages from the same code.</p>
{f1}
{card("live","Give every package a fingerprint",2,"<p>A <strong>fingerprint</strong> is a short code that is calculated from the content, for example with SHA-256. If one letter changes, the fingerprint changes. A name such as &quot;114&quot; or &quot;latest&quot; can be put on any package. A fingerprint cannot.</p>"+tbl(("On AWS","What helps you"),[("Lambda","A published version never changes. Lambda also shows the SHA-256 of its package, as <code>CodeSha256</code>"),("Containers in Amazon ECR","Switch on <strong>tag immutability</strong>. Then nobody can push another image with a name that is already used")])," open")}
{card("live","Why two builds are different",1,"<p>A library has a new version. The build computer was updated. Somebody changed a file in between. Or the build puts the time into the package. You can reduce this by writing down the exact version of each library. But it is easier not to build twice.</p>")}
{card("self","Settings are not part of the package",1,"<p>Test and live need different addresses and passwords. If you put them into the package, you need two packages. So let the program read them when it starts, from Systems Manager Parameter Store or Secrets Manager. But write down their versions too: a changed setting can break a release as easily as changed code.</p>")}''')
body += part(2,"a release line","From a change to the clinics",5,f'''<p class="lede">A release line does the same steps in the same order, every time, also on a Friday at five. On AWS, <strong>CodePipeline</strong> moves the package from step to step, and <strong>CodeBuild</strong> runs the build and the tests.</p>
<p><strong>Try it.</strong> One week, four small accidents. Which release line has four quiet days?</p>
<div class="lp-box" id="line-lab"></div>
{card("live","Three rules that surprise people",2,tbl(("Rule","What it means for you"),[("A newer change can overtake","By default, a waiting release is stopped when a newer one arrives behind it. The older one does not come back"),("An approval waits for seven days","If nobody answers, the step counts as failed. So a forgotten email stops a release"),("Going back is not switched on","A stage can go back to the last good release by itself, but you have to set this")])," open")}
{card("live","What a person should approve",1,"<p>&quot;Approve?&quot; is a bad question, because everybody says yes. Show the fingerprint, what changed, what the tests said, and how to go back. If nobody ever says no, ask yourself what the step is for.</p>")}
{card("self","A file for CodeBuild",2,"<div class='prompt-box good'><span class='label'>★ buildspec.yml</span>"+esc(SPEC)+"</div><p>With <code>--require-hashes</code>, pip refuses a library whose content is not exactly what you wrote down. The part <code>artifacts</code> is what the next step receives. This file is an example, and it has not been run in CodeBuild.</p>")}
{card("self","Go deeper",1,"<p>"+lk("learn-gitlab-scalr-aws-with-phoebe","GitLab, Scalr and AWS")+" builds a release line with other tools. "+lk("learn-dataops-with-phoebe","DataOps")+" shows what to test, and when.</p>")}''')
body += part(3,"separate accounts","A wall between test and live",5,f'''<p class="lede">In one shared account, a script for test data can reach the real bookings. In two accounts, it cannot, unless somebody opens a door. The release line needs such a door. Most people do not.</p>
{f2}
{card("live","Three things that are easily forgotten",2,"<p>The packages lie in a bucket in the tools account, and the live account has to read them. For this, you need:</p><ol><li>a <strong>role</strong> in the live account that the release line may use,</li><li>a <strong>bucket policy</strong> that lets the live account read the packages,</li><li>your <strong>own KMS key</strong> for the bucket, with permission for the live account. The key that AWS makes for you cannot be shared.</li></ol><p>If you get &quot;access denied&quot;, look at the key first.</p>"," open")}
{card("live","Who may do what",1,tbl(("Who","Test account","Live account"),[("Developer","Almost everything","Read logs and numbers"),("Release line","Release","Release, and nothing else"),("Person on duty","Almost everything","Repair, for a limited time, and written down")]))}
{real("The emergency door.","One day, the release line itself is broken, and patients are waiting. Decide today who may release by hand, how, and who gets a message about it. An unused emergency door is fine. An unknown one is not.")}''')
body += drill(2,"Find the package that changed","24 releases went live in March, and all 24 have a green test somewhere. Four of them should not have gone live. Find them, and find what was different in R-114. Work without AI the first time.",[
 step("<strong>Look before you code (3 min).</strong> Open <code>starter/session-02/events.csv</code>, and follow R-104 and R-107 with your finger. Both were built twice. Why is one fine and the other not?"),
 fails(2),
 step("<strong>Fill in <code>drill.py</code>, one function at a time (17 min).</strong> <code>problems</code> is the important one. Always compare with the package that is live.","★ The five functions","fingerprint(files)          the same content, the same 8 letters\ndifference(a, b)            only in a, only in b, changed\nhistory(events, release)    the last event of each step, until live\nproblems(steps)             why it should not have gone live\nreview(events)              every release with a problem"),
 step("<strong>Print the report (1 min).</strong> Run <code>python3 drill.py</code>. What did the library change, and why did no test see it?","★ What you should see",report(2)),
 step("<strong>Tell the team (3 min).</strong> Out loud, in under a minute: what happened with R-114, and which one change stops it from happening again? Then stop the timer.")],
 tip("One good answer.",'"Our tests were right, but they looked at another package. For R-114, we built a second time for live, and in between, a calendar library had changed. I want one build for each release, and the release line should stop if the fingerprint of the tested package and the live package are different. In March, that would have stopped R-114. For the other three, we need the same check on the approval and on the tests."')
 +answer(2,"def fingerprint")
 +card("self","Stretch: how did the others get through?",10,"<p>R-120 was tested only after it was live. In R-122, the last test failed, and an earlier one was green. For each of the four, write one sentence that begins with &quot;The release line should ...&quot;. Then ask: could a person still go around it?</p>"))
body += ending(2,["<strong>Repeat the drill in a week</strong> from a blank <code>drill.py</code>. Aim to beat your time.","<strong>Do it once with an AI assistant.</strong> Ask it which releases were bad, without telling it how many. Does it count the green test of R-120?","<strong>Look at your last release at work.</strong> Can you prove that the tested package is the live one? How long does it take you?"],
 [(1,"All tests passed. The package was then built again for live, from the same code. What do you know about the live package?",["It is the same, because the code is the same","Not enough: a library may have changed between the builds","It is safe, because the tests are green","It is newer, so it is better"],"The tests say something about the package that they used. Build once, and compare fingerprints."),
  (2,"A pipeline waits for an approval. The person is on holiday for two weeks. What happens?",["It waits until they are back","It continues after one day","The approval fails after seven days","It asks somebody else"],"After seven days without an answer, the step counts as failed. Name more than one person who may approve."),
  (0,"The release line is in one account, and live is in another. The role and the bucket policy are right, but you still get &quot;access denied&quot;. What do you check?",["The KMS key: it has to be your own, and shared with the live account","The size of the package","The approval step","The version number of Lambda"],"The package is encrypted. The live account has to be allowed to use the key, and the key that AWS makes for you cannot be shared.")],
 [(1,"AWS CodePipeline User Guide","Overtaking, approvals and their seven days, going back, pipelines across accounts; read 2026-12-25"),(1,"AWS CodeBuild User Guide","The build file, its steps and artifacts; read 2026-12-25"),(1,"AWS Lambda and Amazon ECR guides","Versions that never change, CodeSha256, names that cannot be used twice"),(1,"DevOps Engineer - Professional exam guide","Domain 1 in part: release lines, packages, tests"),(0,"CodeArtifact, CodeCommit, EC2 Image Builder","Named in the exam, not practised here"),(1,"Brackenhall Clinics","Constructed example. The releases, dates and faults are invented")],
 [("Build once","Two builds can be two packages."),("Fingerprint","A name can move. A fingerprint cannot."),("Compare with live","Tested = approved = live."),("Newer overtakes","An old release may silently stop."),("Seven days","Then an approval has failed."),("Two accounts","Role, bucket policy, own key.")],
 "How many patients see the bad version? Even a tested package can be wrong. Next, you send it to a few patients first, and find out that a few are sometimes far too few.")
shell(2,'Build it <span class="accent">once</span>',"All tests were green, and still the clinics got something that nobody had tested. This session shows how to follow one package from the first test to the patients.",desc,CHIPS,"Package, line, accounts",body,scripts=("labs.js",))
