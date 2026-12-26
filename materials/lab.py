"""The AWS lab guide. Uses the session page frame, with the session parts taken out."""
import re
import pagelib
from pagelib import *
code = lambda label, c: f'<div class="prompt-box good"><span class="label">★ {label}</span>{esc(c)}</div>'
f1 = fig("la", 340, "A small function plays the patients and makes bookings. The name live sends 90 percent to the old version and 10 percent to the new one. An alarm counts the errors. During a release, CodeDeploy goes back. After a release, your own repair goes back.",
 "one door called live, two versions behind it, and two helpers",
 R(30,96,140,64)+R(250,96,120,64,C["t50"])+R(470,40,160,60,C["soft"])+R(470,150,160,60,C["warm"])+R(700,96,150,64)+R(250,250,200,56,C["w50"])+R(530,250,220,56,C["w50"])
 +A("la","M174 128 L245 128")+A("la","M374 116 L465 76")+A("la","M374 140 L465 174")+A("la","M634 174 L695 144")+A("la","M716 164 L672 230 L400 230 L400 246",True)+A("la","M790 164 L720 246",True),
 T("laH",46,124,"Patients")+T("laS",46,144,"send.sh")+T("laH",266,124,"live")+T("laS",266,144,"the only door")+T("laH",486,66,"Old version")+T("laS",486,86,"90% of bookings")+T("laH",486,176,"New version")+T("laS",486,196,"10% for 5 minutes")+T("laH",716,124,"Alarm")+T("laS",716,144,"2 errors a minute")
 +T("laH",266,276,"CodeDeploy goes back")+T("laS",266,294,"during a release")+T("laH",546,276,"Your repair goes back")+T("laS",546,294,"at any other time"),27)
SIGNIN = "aws --version\naws login\naws sts get-caller-identity"
DEPLOY = "export AWS_DEFAULT_REGION=us-east-1\naws cloudformation deploy --stack-name brackenhall-booking \\\n  --template-file template.yaml --capabilities CAPABILITY_IAM"
LIVE = "aws lambda publish-version --function-name brackenhall-booking \\\n  --query Version --output text\naws lambda create-alias --function-name brackenhall-booking \\\n  --name live --function-version 1"
STATE = "aws cloudwatch describe-alarms --alarm-names brackenhall-booking-errors \\\n  --query \"MetricAlarms[0].StateValue\" --output text"
WHO = "aws lambda get-alias --function-name brackenhall-booking --name live"
ON = "aws cloudformation deploy --stack-name brackenhall-booking \\\n  --template-file template.yaml --capabilities CAPABILITY_IAM \\\n  --parameter-overrides Repair=on"
RUNS = "aws ssm describe-automation-executions \\\n  --filters Key=DocumentNamePrefix,Values=brackenhall-go-back \\\n  --query \"AutomationExecutionMetadataList[].[ExecutionStartTime,AutomationExecutionStatus]\""
HAND = "aws lambda update-function-configuration \\\n  --function-name brackenhall-booking --timeout 15 --query Timeout"
DRIFT = "aws cloudformation detect-stack-drift --stack-name brackenhall-booking\nsleep 30\naws cloudformation describe-stack-resource-drifts \\\n  --stack-name brackenhall-booking \\\n  --stack-resource-drift-status-filters MODIFIED DELETED \\\n  --query \"StackResourceDrifts[].[LogicalResourceId,PropertyDifferences]\""
NORMAL = "aws cloudformation deploy --stack-name brackenhall-booking \\\n  --template-file template.yaml --capabilities CAPABILITY_IAM"
BACK = "aws cloudformation create-change-set --stack-name brackenhall-booking \\\n  --change-set-name put-back --use-previous-template \\\n  --deployment-mode REVERT_DRIFT --capabilities CAPABILITY_IAM \\\n  --parameters ParameterKey=Repair,UsePreviousValue=true\naws cloudformation wait change-set-create-complete \\\n  --stack-name brackenhall-booking --change-set-name put-back\naws cloudformation describe-change-set --stack-name brackenhall-booking \\\n  --change-set-name put-back \\\n  --query \"Changes[].ResourceChange.[LogicalResourceId,Action,Replacement]\""
GO = "aws cloudformation execute-change-set --stack-name brackenhall-booking \\\n  --change-set-name put-back\naws cloudformation wait stack-update-complete --stack-name brackenhall-booking"
desc = "Release a bad version on your own AWS account, once with many bookings and once with very few. Measure how many patients see it, and let a repair run by itself. About 90 minutes, probably under one dollar."
body = intro("In session 3, you calculated that a careful release can miss a fault if there are too few bookings. Now you try it on a real account. You release the same bad version twice: once on a busy morning, and once on a quiet one. Then you write down what the alarm saw.",
 "Your own times and counts for an incident story: how many bookings failed, how long it took, and what went back by itself.")
body += sec("prepare","Before the lab","Prepare your account","",f'''<p class="lede">If you did the lab in {lk("learn-aws-serverless-with-phoebe","Serverless and Event-Driven Apps")}, use the same account. If not, do its section &quot;Prepare your account&quot; first. Plan about 90 minutes. This guide has not been timed yet.</p>
<div class="callout tip"><p><strong>Which AWS sign-up do you have?</strong> This lab uses the region <code>us-east-1</code>. AWS now has two ways to sign up, and the simple one, &quot;Sign up for AWS (new)&quot;, does not offer this region. For a new account, choose <a href="https://docs.aws.amazon.com/accounts/latest/reference/sign-up-for-aws.html">Sign up for AWS (advanced) ↗</a>. If you already have the simple one, you can <a href="https://docs.aws.amazon.com/accounts/latest/reference/activate-advanced-features.html">activate the advanced features ↗</a>. But this needs the Paid plan, and it removes your spend limit, so set a budget alert first. Or write the name of your own region in the commands, in place of <code>us-east-1</code>. Nobody has tested that yet.</p></div>
{card("live","1. What it costs",2,tbl(("Part","Price","This lab"),[("Lambda","The first million calls each month are free","About 15,000 bookings"),("CloudWatch","10 alarm metrics and 5 GB of logs each month are free","One alarm and few logs"),("Systems Manager","$0.002 for each step of a runbook","A few steps"),("CodeDeploy","I found no price for Lambda releases on AWS's page","A handful of releases")]).replace("I found no price","No price found")+"<p>Probably well under $1. Prices for US East (N. Virginia), read in December 2026. Check that your budget alert is still there.</p>"," open")}
{card("live","2. May your account do this?",1,"<p>AWS offers a Free plan and a Paid plan. Its pages do not say clearly whether CodeDeploy works on the Free plan. If step 1 or 2 says that you are not allowed to use it, that is probably the reason. On the Paid plan, everything above your credits is charged to you, so decide with care.</p>")}
{card("live","3. Your tools",1,"<p>You need the AWS CLI, version 2.32 or later, and Python 3. Use your own user, not root. You also need <strong>two terminal windows</strong>: in one, the patients book, and in the other, you release.</p>"+code("In the lab folder: check, and sign in",SIGNIN))}''')
body += sec("deploy","Step 1","Put it on AWS","",'<p class="lede">One file, <code>lab/template.yaml</code>, describes everything. Read it before you deploy it.</p>'+f1+'<div class="steps">'
 +step("<strong>Find three things in the file.</strong> When does the alarm start? Which release plan is used? What may the repair do, and what may it not do?")
 +step("<strong>Deploy it.</strong>","★ In the lab folder",DEPLOY)
 +step("<strong>Make version 1, and open the door.</strong> <code>live</code> is a name that points to a version. Patients only know this name. The first command should print 1.","★ Once only",LIVE)
 +step("<strong>Make 60 bookings in one minute.</strong> You should see <code>version 1 ok: 60</code>.","★ Are the patients there?","bash send.sh 60 1")+'</div>')
body += sec("good","Step 2","Release a good version","",'<p class="lede">Watch how 10% go to the new version, and everybody after five minutes.</p><div class="steps">'
 +step("<strong>Window 1: a busy morning.</strong> 600 bookings a minute, for 9 minutes. Each line shows one minute, and it appears when the minute is over.","★ Window 1","bash send.sh 600 9")
 +step("<strong>Window 2: release.</strong> If you open a new window, run the <code>export</code> line from step 1 there too.","★ Window 2","bash release.sh good.py")
 +step("<strong>Compare the two windows.</strong> In which minute does version 2 appear? How many bookings does it get? When does version 1 disappear?")+'</div>')
body += sec("bad","Step 3","Release a bad one on a busy morning","",'<p class="lede">Open <code>bad.py</code>. It fails for about one booking in twenty. Guess first: how many bookings will fail before it is gone?</p><div class="steps">'
 +step("<strong>Window 1: the same busy morning.</strong>","★ Window 1","bash send.sh 600 9")
 +step("<strong>Window 2: release it.</strong> Write down the time when you start, and the time when it stops.","★ Window 2","bash release.sh bad.py")
 +step("<strong>Count.</strong> Add up the failed bookings in window 1. Your alarm needs two failures in one minute. In theory, there are about three each minute, so it should start soon. But numbers reach CloudWatch with a delay. How long did it really take?")
 +step("<strong>Who is live now?</strong> It should be version 2, and nothing else.","★ Check",WHO)+'</div>'+tip("If it did not stop","Bad luck is possible: in some minutes, only one booking fails. If everybody has the bad version now, note this too. It is a true result. Send everybody back with <code>aws lambda update-alias --function-name brackenhall-booking --name live --function-version 2</code>, and try again."))
body += sec("quiet","Step 4","The same version, on a quiet morning","",'<p class="lede">The same bad version, the same alarm, the same plan. Only the number of bookings is different.</p><div class="steps">'
 +step("<strong>Wait until the alarm is quiet again.</strong> It should print <code>OK</code>. A release cannot begin well while the alarm is still on.","★ OK?",STATE)
 +step("<strong>Window 1: two bookings a minute.</strong>","★ Window 1","bash send.sh 2 8")
 +step("<strong>Window 2: release it again.</strong>","★ Window 2","bash release.sh bad.py")
 +step("<strong>What does the release say?</strong> Probably <code>Succeeded</code>. The new version had about one booking in five minutes. Now it is live for everybody, and nobody knows. Leave it there for the next step.")+'</div>'+tip("What would have found it?","60 test bookings before the first patient. CodeDeploy can start a function for this, before any traffic moves. If you have time, add it to the template: the step is called <code>BeforeAllowTraffic</code>."))
body += sec("repair","Step 5","Repair it by itself","",'<p class="lede">The release is over, so CodeDeploy does nothing more here. Now your own repair has to help. It is in the template, but it is still switched off.</p><div class="steps">'
 +step("<strong>Read the repair first.</strong> Find <code>go_back</code> in the template. When does it do nothing? When does it stop and ask for a person?")
 +step("<strong>Switch it on.</strong>","★ The same file, one new setting",ON)
 +step("<strong>The clinics open.</strong> Many patients book now, and many more bookings fail than before, because everybody has the bad version.","★ Window 1","bash send.sh 600 8")
 +step("<strong>Do nothing.</strong> This is the difficult part. In which minute do the failures end?")
 +step("<strong>Look at what it did.</strong>","★ The runs of your repair",RUNS)
 +step("<strong>Compare.</strong> How many bookings failed in step 3, and how many in this step? Why is the difference so big, although the alarm is the same?")+'</div>')
body += sec("hand","Step 6","Change it by hand","",'<p class="lede">Now you are T. Okafor on a Friday evening. You change one setting, and you do not tell the file.</p><div class="steps">'
 +step("<strong>Set the time limit to 15 seconds.</strong> The file says 5.","★ By hand",HAND)
 +step("<strong>Did the patients notice?</strong> No. They use a published version, and a published version never changes. Only the next release would get the 15 seconds. This is what makes changes by hand so hard to find.")
 +step("<strong>Deploy the file again.</strong> The file has not changed, so CloudFormation says that there is nothing to do.","★ A normal update",NORMAL)
 +step("<strong>Ask what is really there.</strong> You should see the time limit, with 5 expected and 15 found. It does not report your new code, because it never compares the code of a function.","★ Find the difference",DRIFT)
 +step("<strong>Prepare to put it back.</strong> Read the list before you go on. Is there anything that you did not expect?","★ A preview that also sees changes by hand",BACK)
 +step("<strong>Put it back.</strong>","★ Only after you have read the list",GO)
 +step("<strong>Check that <code>live</code> still points to version 2.</strong> The door is not in the file, so CloudFormation should not touch it.","★ Check",WHO)+'</div>')
body += sec("remove","Step 7","Remove everything","",'<p class="lede">This deletes the booking service, its logs and its alarm, and it cannot be undone. Before you do it, copy your notes and the lines from window 1.</p><div class="steps">'
 +step("<strong>Delete the last-good note and the stack.</strong> The release script made the note, so the stack does not know it.","★ All of it","aws ssm delete-parameter --name /brackenhall/last-good\naws cloudformation delete-stack --stack-name brackenhall-booking\naws cloudformation wait stack-delete-complete --stack-name brackenhall-booking")
 +step("<strong>Check that it is gone.</strong> AWS should answer that the stack does not exist. Look at Billing again tomorrow, because costs appear with a delay.","★ Check","aws cloudformation describe-stacks --stack-name brackenhall-booking")
 +'</div>'+card("live","Write it down for an interview",10,"<ol><li>What did you release, and what was wrong with it?</li><li>How many bookings failed on the busy morning, and how long did it take?</li><li>Why did the same check miss it on the quiet morning?</li><li>What did you change so that this does not happen again?</li></ol><p>Use the form from session 6, <code>report.md</code>. Say that the clinic is invented. The times and the counts are yours.</p>"))
body += sec("official","Sources covered","What this lab uses, and where it came from","",'<div class="covered">'+"".join(cov(*s) for s in [
 (1,"AWS CodeDeploy User Guide","The release file for Lambda, the 10% plan, alarms and going back; read 2026-12-25"),
 (1,"AWS Systems Manager and Amazon EventBridge guides","A runbook with a script, started by the event of an alarm; read 2026-12-25"),
 (1,"AWS CloudFormation User Guide","Finding changes by hand, and putting them back; read 2026-12-25"),
 (1,"The template and the programs","The template passed AWS's template checker. The programs and the repair were tested on one Mac with a stand-in for AWS"),
 (0,"The release itself","It has not been run on a real AWS account yet. How fast the alarm reacts, and how many bookings fail, is for you to measure"),
 (1,"Brackenhall Clinics","Constructed example. Never use real patient data")])+'</div>')
body += '<div class="callout next"><span class="nx-pill">Next</span><p>You have done the whole course. Tell the story of the quiet morning to a friend in two minutes, with both numbers. Then go back to the <a href="../index.html">course home</a> and repeat the drill that you liked least.</p></div>'
def frame(page, h1, sub, body, chips, label, time, back, scripts=()):
    """A page outside the six sessions, in the same frame."""
    pagelib.PAGES.append(page)
    shell(7, h1, sub, body[0], chips, "x", body[1], scripts=scripts)
    pagelib.PAGES.pop()
    p = ROOT/"courses"/page[0]; h = p.read_text()
    for a, b in [("Session 7 · ", ""), ("Session 7 of 6", label), ('<span class="chip time">45 min</span>', f'<span class="chip time">{time}</span>'), (f'<a href="{LAB[0]}">Next: {LAB[1]} →</a>', back)]:
        assert a in h, a
        h = h.replace(a, b)
    h, k = re.subn(r'<div class="agenda">.*?</div>\n', "", h, count=1, flags=re.S); assert k
    p.write_text(h.replace(f'<script src="../assets/timer.js{V}"></script>\n', ""))
if __name__ in ("__main__", "<run_path>"):
    frame(LAB, 'AWS lab: <span class="accent">release a bad version</span>', "The same bad version, once on a busy morning and once on a quiet one. Count who sees it, let it repair itself, and remove everything.", (desc, body), LEVEL+'<span class="chip audience">Needs your own AWS account</span><span class="chip audience">Probably under $1</span>', "AWS lab", "About 90 min", '<a href="../index.html">Course home →</a>')
